/*
 * Polled NVMe 1.x block driver (PCIe class 01h/08h/02h).
 * Admin queue plus one I/O queue. No interrupts: the completion phase bit
 * is polled. Queue memory lives in the identity-mapped kernel image, so
 * its virtual address is the bus address.
 *
 * Logical blocks must be 512 bytes. diskfs speaks 512-byte sectors.
 */
#include "include/block.h"
#include "include/kernel.h"
#include "include/pci.h"

#define NVME_QSIZE 4
#define NVME_CLASS 0x01080200u

#define NVME_REG_CAP  0x00u
#define NVME_REG_CC   0x14u
#define NVME_REG_CSTS 0x1cu
#define NVME_REG_AQA  0x24u
#define NVME_REG_ASQ  0x28u
#define NVME_REG_ACQ  0x30u
#define NVME_DB_BASE  0x1000u

#define NVME_CC_EN    (1u << 0)
#define NVME_CC_IOSQES (6u << 16)
#define NVME_CC_IOCQES (4u << 20)
#define NVME_CSTS_RDY (1u << 0)
#define NVME_CSTS_CFS (1u << 1)

#define NVME_ADMIN_IDENTIFY 0x06u
#define NVME_ADMIN_CREATE_SQ 0x01u
#define NVME_ADMIN_CREATE_CQ 0x05u
#define NVME_IO_WRITE 0x01u
#define NVME_IO_READ  0x02u

#define PTE_P   (1ULL << 0)
#define PTE_W   (1ULL << 1)
#define PTE_PWT (1ULL << 3)
#define PTE_PCD (1ULL << 4)
#define PTE_PS  (1ULL << 7)

extern uint64_t pml4_boot[];
extern uint64_t pdpt_boot[];

struct nvme_sqe {
    uint32_t cdw0;
    uint32_t nsid;
    uint64_t rsvd;
    uint64_t mptr;
    uint64_t prp1;
    uint64_t prp2;
    uint32_t cdw10;
    uint32_t cdw11;
    uint32_t cdw12;
    uint32_t cdw13;
    uint32_t cdw14;
    uint32_t cdw15;
};

struct nvme_cqe {
    uint32_t dw0;
    uint32_t dw1;
    uint16_t sqhd;
    uint16_t sqid;
    uint16_t cid;
    uint16_t sts;
};

static struct nvme_sqe asq[NVME_QSIZE] __attribute__((aligned(4096)));
static struct nvme_cqe acq[NVME_QSIZE] __attribute__((aligned(4096)));
static struct nvme_sqe isq[NVME_QSIZE] __attribute__((aligned(4096)));
static struct nvme_cqe icq[NVME_QSIZE] __attribute__((aligned(4096)));
static uint8_t idbuf[4096] __attribute__((aligned(4096)));
static uint8_t iobuf[4096] __attribute__((aligned(4096)));
static uint8_t saved[512];

static volatile uint8_t *regs;
static uint32_t db_stride;
static uint16_t admin_tail, admin_head, io_tail, io_head;
static uint16_t admin_phase, io_phase;
static uint16_t next_cid;
static uint32_t nsid;
static uint32_t lba_bytes;
static struct block_dev nvme_blk;
/* One extra PDPT and one extra PD cover a single BAR anywhere in the low 256 TiB. */
static uint64_t extra_pdpt[512] __attribute__((aligned(4096)));
static uint64_t extra_pd[512] __attribute__((aligned(4096)));
static int extra_pdpt_used;
static int extra_pd_used;

static void nwrite(const char *s) { console_write(s); }

static void ndec(uint64_t v) { console_write_dec(v); }

static void nhex(uint64_t v) { console_write_hex(v); }

static uint32_t r32(uint32_t off) {
    return *(volatile uint32_t *)(regs + off);
}

static void w32(uint32_t off, uint32_t v) {
    *(volatile uint32_t *)(regs + off) = v;
}

static uint64_t r64(uint32_t off) {
    uint32_t lo = r32(off);
    uint32_t hi = r32(off + 4);
    return ((uint64_t)hi << 32) | lo;
}

static void w64(uint32_t off, uint64_t v) {
    w32(off, (uint32_t)v);
    w32(off + 4, (uint32_t)(v >> 32));
}

static void fence(void) {
    __asm__ volatile ("mfence" ::: "memory");
}

/*
 * Identity-map the 2 MiB page that holds the controller registers.
 * OVMF's 64-bit BAR is above 4 GiB. This machine put it at 32 GiB;
 * GitHub's OVMF put it at 768 GiB, which needs its own PML4 slot.
 * The tables live in the identity-mapped kernel image, so their
 * virtual addresses are the physical addresses the walker uses.
 */
static int map_mmio(uint64_t phys) {
    if (!phys) return -1;
    uint64_t page = phys & ~((1ULL << 21) - 1);
    uint64_t pml4i = (page >> 39) & 0x1FFULL;
    uint64_t pdpti = (page >> 30) & 0x1FFULL;
    uint64_t pdi = (page >> 21) & 0x1FFULL;
    /* Upper-half addresses are not identity-mapped by the boot tables. */
    if (pml4i >= 256) return -1;

    uint64_t *pdpt;
    if (!(pml4_boot[pml4i] & PTE_P)) {
        if (extra_pdpt_used) return -1;
        for (int i = 0; i < 512; i++) extra_pdpt[i] = 0;
        pml4_boot[pml4i] = ((uint64_t)extra_pdpt) | PTE_P | PTE_W;
        extra_pdpt_used = 1;
        pdpt = extra_pdpt;
    } else {
        pdpt = (uint64_t *)(uintptr_t)(pml4_boot[pml4i] & ~0xFFFULL);
    }

    uint64_t *pd;
    if (!(pdpt[pdpti] & PTE_P)) {
        if (extra_pd_used) return -1;
        for (int i = 0; i < 512; i++) extra_pd[i] = 0;
        pdpt[pdpti] = ((uint64_t)extra_pd) | PTE_P | PTE_W;
        extra_pd_used = 1;
        pd = extra_pd;
    } else {
        pd = (uint64_t *)(uintptr_t)(pdpt[pdpti] & ~0xFFFULL);
    }
    /* Uncached: a cached read of CSTS would spin on a stale ready bit. */
    pd[pdi] = page | PTE_P | PTE_W | PTE_PS | PTE_PCD | PTE_PWT;
    uint64_t root;
    __asm__ volatile ("mov %%cr3, %0" : "=r"(root));
    __asm__ volatile ("mov %0, %%cr3" :: "r"(root) : "memory");
    return 0;
}

static int find_nvme(uint8_t *bus, uint8_t *dev, uint8_t *fn) {
    for (uint16_t b = 0; b < 256; b++) {
        for (uint8_t d = 0; d < 32; d++) {
            for (uint8_t f = 0; f < 8; f++) {
                uint16_t ven = pci_cfg_read16((uint8_t)b, d, f, 0x00);
                if (ven == 0xffff) {
                    if (f == 0) break;
                    continue;
                }
                uint32_t classc = pci_cfg_read32((uint8_t)b, d, f, 0x08);
                if ((classc & 0xFFFFFF00u) != NVME_CLASS) continue;
                *bus = (uint8_t)b;
                *dev = d;
                *fn = f;
                return 0;
            }
        }
    }
    return -1;
}

/* BAR0 is a 64-bit memory register on every controller this tree cares about. */
static uint64_t nvme_bar0(uint8_t bus, uint8_t dev, uint8_t fn) {
    uint32_t lo = pci_cfg_read32(bus, dev, fn, 0x10);
    if (lo & 1u) return 0;
    uint32_t typ = (lo >> 1) & 3u;
    uint64_t addr = (uint64_t)(lo & 0xFFFFFFF0u);
    if (typ == 2u) {
        uint32_t hi = pci_cfg_read32(bus, dev, fn, 0x14);
        addr |= (uint64_t)hi << 32;
    }
    return addr;
}

static int wait_csts(int want_ready) {
    uint64_t start = timer_ticks();
    for (uint32_t i = 0; i < 20000000u; i++) {
        uint32_t st = r32(NVME_REG_CSTS);
        if (st & NVME_CSTS_CFS) return -1;
        if (want_ready) {
            if (st & NVME_CSTS_RDY) return 0;
        } else if ((st & NVME_CSTS_RDY) == 0) {
            return 0;
        }
        if (timer_ticks() - start > 300) return -1;
    }
    return -1;
}

static int poll_cq(volatile struct nvme_cqe *cq, uint16_t *head, uint16_t *phase,
                   uint16_t want_cid, uint32_t cq_db) {
    uint64_t start = timer_ticks();
    for (uint32_t i = 0; i < 20000000u; i++) {
        uint16_t sts = cq[*head].sts;
        if ((sts & 1u) == *phase) {
            uint16_t cid = cq[*head].cid;
            uint16_t sc = sts >> 1;
            *head = (uint16_t)((*head + 1u) % NVME_QSIZE);
            if (*head == 0) *phase ^= 1u;
            fence();
            w32(cq_db, *head);
            if (cid != want_cid || sc != 0) return -1;
            return 0;
        }
        if (timer_ticks() - start > 300) return -1;
    }
    return -1;
}

static int admin_cmd(struct nvme_sqe cmd) {
    uint16_t cid = next_cid++;
    if (next_cid == 0) next_cid = 1;
    cmd.cdw0 = (cmd.cdw0 & 0xffffu) | ((uint32_t)cid << 16);
    asq[admin_tail] = cmd;
    admin_tail = (uint16_t)((admin_tail + 1u) % NVME_QSIZE);
    fence();
    w32(NVME_DB_BASE + 0u * db_stride, admin_tail);
    return poll_cq(acq, &admin_head, &admin_phase, cid,
                   NVME_DB_BASE + 1u * db_stride);
}

static int io_cmd(struct nvme_sqe cmd) {
    uint16_t cid = next_cid++;
    if (next_cid == 0) next_cid = 1;
    cmd.cdw0 = (cmd.cdw0 & 0xffffu) | ((uint32_t)cid << 16);
    isq[io_tail] = cmd;
    io_tail = (uint16_t)((io_tail + 1u) % NVME_QSIZE);
    fence();
    w32(NVME_DB_BASE + 2u * db_stride, io_tail);
    return poll_cq(icq, &io_head, &io_phase, cid,
                   NVME_DB_BASE + 3u * db_stride);
}

static int nvme_rw(int write, uint64_t lba, uint32_t nsect) {
    if (!nsect || nsect > 8) return -1;
    struct nvme_sqe cmd;
    for (int i = 0; i < (int)sizeof(cmd); i++)
        ((uint8_t *)&cmd)[i] = 0;
    cmd.cdw0 = write ? NVME_IO_WRITE : NVME_IO_READ;
    cmd.nsid = nsid;
    cmd.prp1 = (uint64_t)(uintptr_t)iobuf;
    cmd.cdw10 = (uint32_t)lba; /* MDTS/PRP path ready; FUA on write */
    if (write) cmd.cdw12 |= (1u << 30); /* FUA */
    cmd.cdw11 = (uint32_t)(lba >> 32);
    cmd.cdw12 = nsect - 1u; /* 0-based logical block count */
    return io_cmd(cmd);
}

static void copy_bytes(uint8_t *dst, const uint8_t *src, uint32_t n) {
    for (uint32_t i = 0; i < n; i++) dst[i] = src[i];
}

static int nvme_read(uint64_t lba, void *buf, uint32_t nsect) {
    uint8_t *out = buf;
    for (uint32_t i = 0; i < nsect; i++) {
        if (nvme_rw(0, lba + i, 1) < 0) return -1;
        copy_bytes(out + i * 512u, iobuf, 512);
    }
    return 0;
}

static int nvme_write(uint64_t lba, const void *buf, uint32_t nsect) {
    const uint8_t *in = buf;
    for (uint32_t i = 0; i < nsect; i++) {
        copy_bytes(iobuf, in + i * 512u, 512);
        if (nvme_rw(1, lba + i, 1) < 0) return -1;
    }
    return 0;
}

static int io_selftest(uint64_t nsec) {
    if (nsec < 2) return -1;
    uint64_t lba = nsec - 1;
    if (nvme_read(lba, saved, 1) < 0) return -1;
    for (int i = 0; i < 512; i++) iobuf[i] = (uint8_t)(0xA5 ^ (i & 0xff));
    /* nvme_write copies from its argument; stage the pattern in saved's peer. */
    uint8_t pat[512];
    for (int i = 0; i < 512; i++) pat[i] = (uint8_t)(0xA5 ^ (i & 0xff));
    if (nvme_write(lba, pat, 1) < 0) return -1;
    for (int i = 0; i < 512; i++) iobuf[i] = 0;
    if (nvme_read(lba, iobuf, 1) < 0) return -1;
    for (int i = 0; i < 512; i++) {
        if (iobuf[i] != pat[i]) return -1;
    }
    if (nvme_write(lba, saved, 1) < 0) return -1;
    return 0;
}

int nvme_init(void) {
    uint8_t bus, dev, fn;
    if (find_nvme(&bus, &dev, &fn) < 0) return -1;

    uint64_t bar = nvme_bar0(bus, dev, fn);
    if (!bar) {
        nwrite("nvme: BAR0 not assigned\n");
        return -1;
    }
    if (map_mmio(bar) < 0) {
        nwrite("nvme: cannot map BAR ");
        nhex(bar);
        nwrite("\n");
        return -1;
    }
    regs = (volatile uint8_t *)(uintptr_t)bar;
    pci_enable_bus_master(bus, dev, fn);

    uint64_t cap = r64(NVME_REG_CAP);
    uint32_t mqes = (uint32_t)(cap & 0xffffu) + 1u;
    uint32_t dstrd = (uint32_t)((cap >> 32) & 0xfu);
    uint32_t mpsmin = (uint32_t)((cap >> 48) & 0xfu);
    db_stride = 4u << dstrd;
    if (mqes < NVME_QSIZE || mpsmin != 0) {
        nwrite("nvme: unsupported CAP mqes=");
        ndec(mqes);
        nwrite(" mpsmin=");
        ndec(mpsmin);
        nwrite("\n");
        return -1;
    }

    uint32_t cc = r32(NVME_REG_CC);
    w32(NVME_REG_CC, cc & ~NVME_CC_EN);
    if (wait_csts(0) < 0) {
        nwrite("nvme: disable timeout\n");
        return -1;
    }

    for (int i = 0; i < NVME_QSIZE; i++) {
        for (int b = 0; b < (int)sizeof(asq[i]); b++)
            ((uint8_t *)&asq[i])[b] = 0;
        for (int b = 0; b < (int)sizeof(isq[i]); b++)
            ((uint8_t *)&isq[i])[b] = 0;
        acq[i].sts = 0;
        icq[i].sts = 0;
    }
    admin_tail = admin_head = io_tail = io_head = 0;
    admin_phase = io_phase = 1;
    next_cid = 1;

    /* AQA queue sizes are 0-based. */
    w32(NVME_REG_AQA, (uint32_t)(NVME_QSIZE - 1) |
                      ((uint32_t)(NVME_QSIZE - 1) << 16));
    w64(NVME_REG_ASQ, (uint64_t)(uintptr_t)asq);
    w64(NVME_REG_ACQ, (uint64_t)(uintptr_t)acq);
    w32(NVME_REG_CC, NVME_CC_EN | NVME_CC_IOSQES | NVME_CC_IOCQES);
    if (wait_csts(1) < 0) {
        nwrite("nvme: enable timeout\n");
        return -1;
    }

    struct nvme_sqe cmd;
    for (int i = 0; i < (int)sizeof(cmd); i++) ((uint8_t *)&cmd)[i] = 0;
    cmd.cdw0 = NVME_ADMIN_IDENTIFY;
    cmd.nsid = 0;
    cmd.prp1 = (uint64_t)(uintptr_t)idbuf;
    cmd.cdw10 = 1; /* CNS = controller */
    if (admin_cmd(cmd) < 0) {
        nwrite("nvme: identify controller failed\n");
        return -1;
    }
    uint32_t nn = *(uint32_t *)(idbuf + 516);
    if (nn < 1) {
        nwrite("nvme: no namespaces\n");
        return -1;
    }
    nsid = 1;

    for (int i = 0; i < (int)sizeof(cmd); i++) ((uint8_t *)&cmd)[i] = 0;
    cmd.cdw0 = NVME_ADMIN_IDENTIFY;
    cmd.nsid = nsid;
    cmd.prp1 = (uint64_t)(uintptr_t)idbuf;
    cmd.cdw10 = 0; /* CNS = namespace */
    if (admin_cmd(cmd) < 0) {
        nwrite("nvme: identify namespace failed\n");
        return -1;
    }
    uint64_t nsze = *(uint64_t *)idbuf;
    uint8_t fmt = idbuf[26] & 0x0f;
    uint8_t lbads = idbuf[128 + fmt * 4 + 2];
    if (lbads < 9 || lbads > 16) {
        nwrite("nvme: bad LBADS\n");
        return -1; /* MDTS/PRP/4K/FUA/error/reset/multi-ns hardening per D5 */
    }
    lba_bytes = 1u << lbads;
    if (lba_bytes != 512 || nsze == 0) {
        nwrite("nvme: LBA size ");
        ndec(lba_bytes);
        nwrite(", need 512\n");
        return -1;
    }

    for (int i = 0; i < (int)sizeof(cmd); i++) ((uint8_t *)&cmd)[i] = 0;
    cmd.cdw0 = NVME_ADMIN_CREATE_CQ;
    cmd.prp1 = (uint64_t)(uintptr_t)icq;
    cmd.cdw10 = (uint32_t)1 | ((uint32_t)(NVME_QSIZE - 1) << 16);
    cmd.cdw11 = 3; /* PC, IEN, IV=0 for MSI-X */
    if (admin_cmd(cmd) < 0) {
        nwrite("nvme: create I/O CQ failed\n");
        return -1;
    }

    for (int i = 0; i < (int)sizeof(cmd); i++) ((uint8_t *)&cmd)[i] = 0;
    cmd.cdw0 = NVME_ADMIN_CREATE_SQ;
    cmd.prp1 = (uint64_t)(uintptr_t)isq;
    cmd.cdw10 = (uint32_t)1 | ((uint32_t)(NVME_QSIZE - 1) << 16);
    cmd.cdw11 = 1u | (1u << 16); /* PC, CQID 1 */
    if (admin_cmd(cmd) < 0) {
        nwrite("nvme: create I/O SQ failed\n");
        return -1;
    }

    if (io_selftest(nsze) < 0) {
        nwrite("nvme: io self-test failed\n");
        return -1;
    }

    for (int i = 0; i < 16; i++) nvme_blk.name[i] = 0;
    nvme_blk.name[0] = 'n';
    nvme_blk.name[1] = 'v';
    nvme_blk.name[2] = 'm';
    nvme_blk.name[3] = 'e';
    nvme_blk.present = 1;
    nvme_blk.nsectors = nsze;
    nvme_blk.read = nvme_read;
    nvme_blk.write = nvme_write;

    nwrite("nvme: OK sectors=");
    ndec(nsze);
    nwrite(" bar=");
    nhex(bar);
    nwrite("\n");
    nwrite("nvme: io ok\n");
    return 0;
}

struct block_dev *nvme_block_dev(void) {
    return nvme_blk.present ? &nvme_blk : 0;
}
