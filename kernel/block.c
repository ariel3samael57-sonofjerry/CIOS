#include "include/block.h"
#include "include/arch_hal.h"

struct block_dev *virtio_blk_dev(void);
int virtio_blk_init(void);
struct block_dev *virtio_blk_pci_dev(void);
int virtio_blk_pci_init(void);

#if defined(__x86_64__) || defined(__amd64__)
int nvme_init(void);
struct block_dev *nvme_block_dev(void);
#else
static int nvme_init(void) { return -1; }
static struct block_dev *nvme_block_dev(void) { return 0; }
#endif

static struct block_dev *dev;

int block_init(void) {
    dev = 0;
    /* NVMe is the Nitro root disk. virtio-blk remains the QEMU default. */
    if (nvme_init() == 0) {
        dev = nvme_block_dev();
        if (dev) return 0;
    }
    if (virtio_blk_pci_init() == 0) {
        dev = virtio_blk_pci_dev();
        if (dev) return 0;
    }
    if (virtio_blk_init() == 0) {
        dev = virtio_blk_dev();
        if (dev) return 0;
    }
    return -1;
}

struct block_dev *block_get(void) { return dev; }

/* Async submission ring (single consumer: block_poll). */
static struct block_req *ring[BLOCK_QUEUE_DEPTH];
static uint32_t ring_head, ring_count;

void block_set_dev(struct block_dev *d) {
    dev = d;
    ring_head = 0;
    ring_count = 0;
}

/* 1 when [lba, lba + nsect) lies inside the device (overflow-safe). */
static int in_range(uint64_t lba, uint32_t nsect) {
    if (!dev) return 0;
    if (!dev->nsectors) return 1;                 /* size unknown: let the driver decide */
    if (lba >= dev->nsectors) return 0;
    return (uint64_t)nsect <= dev->nsectors - lba;
}

int block_read(uint64_t lba, void *buf, uint32_t nsect) {
    if (!dev || !dev->read) return -1;
    uint32_t max = 256;
    while (nsect) {
        uint32_t chunk = nsect > max ? max : nsect;
        if (dev->read(lba, buf, chunk)) return -1;
        lba += chunk; buf = (char*)buf + chunk * 512; nsect -= chunk;
    }
    return 0;
}

int block_write(uint64_t lba, const void *buf, uint32_t nsect) {
    if (!dev || !dev->write) return -1;
    uint32_t max = 256;
    while (nsect) {
        uint32_t chunk = nsect > max ? max : nsect;
        if (dev->write(lba, buf, chunk)) return -1;
        lba += chunk; buf = (const char*)buf + chunk * 512; nsect -= chunk;
    }
    return 0;
}

int block_flush(void) {
    if (!dev) return -1;
    if (!dev->flush) return 0;                    /* write-through: nothing cached */
    return dev->flush() ? -1 : 0;
}

int block_discard(uint64_t lba, uint32_t nsect) {
    if (!dev) return -1;
    if (!nsect) return 0;
    if (!in_range(lba, nsect)) return BLOCK_ERANGE;
    if (!dev->discard) return BLOCK_EUNSUPP;      /* advisory: callers may ignore */
    uint32_t max = 65535;                         /* NVMe DSM / virtio discard range cap */
    while (nsect) {
        uint32_t chunk = nsect > max ? max : nsect;
        if (dev->discard(lba, chunk)) return -1;
        lba += chunk; nsect -= chunk;
    }
    return 0;
}

static int run_req(struct block_req *r) {
    switch (r->op) {
    case BLOCK_OP_READ:
        if (!in_range(r->lba, r->nsect)) return BLOCK_ERANGE;
        return block_read(r->lba, r->buf, r->nsect);
    case BLOCK_OP_WRITE:
        if (!in_range(r->lba, r->nsect)) return BLOCK_ERANGE;
        return block_write(r->lba, r->buf, r->nsect);
    case BLOCK_OP_FLUSH:
        return block_flush();
    case BLOCK_OP_DISCARD:
        return block_discard(r->lba, r->nsect);
    }
    return -1;
}

int block_submit(struct block_req *req) {
    if (!req || !dev) return -1;
    if ((req->op == BLOCK_OP_READ || req->op == BLOCK_OP_WRITE) && !req->buf) return -1;
    if ((unsigned)req->op > (unsigned)BLOCK_OP_DISCARD) return -1;
    if (ring_count >= BLOCK_QUEUE_DEPTH) return -1;
    req->status = 1;                              /* in flight */
    ring[(ring_head + ring_count) % BLOCK_QUEUE_DEPTH] = req;
    ring_count++;
    return 0;
}

int block_poll(void) {
    int done = 0;
    /* Complete only what was queued on entry, so a callback that submits
     * follow-up work cannot keep this loop running forever. */
    uint32_t n = ring_count;
    while (n--) {
        struct block_req *r = ring[ring_head];
        ring[ring_head] = 0;
        ring_head = (ring_head + 1) % BLOCK_QUEUE_DEPTH;
        ring_count--;
        r->status = run_req(r);
        done++;
        if (r->done) r->done(r->ctx, r->status);
    }
    return done;
}

int block_pending(void) { return (int)ring_count; }

/* AIFS 4K shim: one 4 KiB AIFS block = BLOCK_SECTORS_PER_4K sectors. */
static int aifs_map(uint64_t blk, uint32_t nblocks, uint64_t *lba, uint32_t *nsect) {
    if (blk > (UINT64_MAX / BLOCK_SECTORS_PER_4K)) return -1;
    if (nblocks > (UINT32_MAX / BLOCK_SECTORS_PER_4K)) return -1;
    *lba = blk * BLOCK_SECTORS_PER_4K;
    *nsect = nblocks * BLOCK_SECTORS_PER_4K;
    return in_range(*lba, *nsect) ? 0 : BLOCK_ERANGE;
}

int aifs_block_read(uint64_t blk, void *buf, uint32_t nblocks) {
    uint64_t lba; uint32_t nsect;
    if (!buf) return -1;
    if (!nblocks) return 0;
    int rc = aifs_map(blk, nblocks, &lba, &nsect);
    return rc ? rc : block_read(lba, buf, nsect);
}

int aifs_block_write(uint64_t blk, const void *buf, uint32_t nblocks) {
    uint64_t lba; uint32_t nsect;
    if (!buf) return -1;
    if (!nblocks) return 0;
    int rc = aifs_map(blk, nblocks, &lba, &nsect);
    return rc ? rc : block_write(lba, buf, nsect);
}

void block_report(void) {
    if (!dev || !dev->present) {
        arch_write("block: no device\n");
        return;
    }
    arch_write("block: ");
    arch_write(dev->name);
    arch_write(" sectors=");
    char buf[24];
    int i = 0;
    uint64_t v = dev->nsectors;
    if (!v) buf[i++] = '0';
    else {
        char t[24]; int n = 0;
        while (v) { t[n++] = '0' + (v % 10); v /= 10; }
        while (n--) buf[i++] = t[n];
    }
    buf[i] = 0;
    arch_write(buf);
    arch_write("\n");
}
