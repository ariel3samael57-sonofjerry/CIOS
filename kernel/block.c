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
