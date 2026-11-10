/*
 * virtio-blk via modern virtio-pci (x86_64 / QEMU virtio-blk-pci).
 * Falls back gracefully if no device found.
 */
#include "include/block.h"
#include "include/pci.h"
#include "include/arch_hal.h"
#include <stdint.h>

#if defined(__x86_64__) || defined(__amd64__)
#include "include/kernel.h"
#define VB_WRITE(s) console_write(s)
#define VB_HEX(v) console_write_hex(v)

/* Boot page tables — map PCI BAR MMIO (often 0xfe000000+) */
extern uint64_t pml4_boot[];
extern uint64_t pdpt_boot[];
static uint64_t pd_pci[512] __attribute__((aligned(4096)));
static int pd_pci_ready;

static void map_mmio_range(uint64_t phys, uint64_t size) {
    uint64_t start = phys & ~((1ULL << 21) - 1);
    uint64_t end = (phys + size + (1ULL << 21) - 1) & ~((1ULL << 21) - 1);
    if (!pd_pci_ready) {
        for (int i = 0; i < 512; i++) pd_pci[i] = 0;
        pd_pci_ready = 1;
    }
    for (uint64_t addr = start; addr < end; addr += (1ULL << 21)) {
        uint64_t pdpti = (addr >> 30) & 0x1FFULL;
        uint64_t pdi = (addr >> 21) & 0x1FFULL;
        uint64_t *pd;
        if (pdpti >= 4)
            continue;
        if (!(pdpt_boot[pdpti] & 1ULL)) {
            pdpt_boot[pdpti] = ((uint64_t)&pd_pci[0]) | 0x03ULL;
            pd = pd_pci;
        } else {
            pd = (uint64_t *)(pdpt_boot[pdpti] & ~0xFFFULL);
        }
        /* Present + Writable + Page Size (2MiB) + PCD (disable cache for MMIO) */
        pd[pdi] = addr | 0x83ULL | (1ULL << 4);
    }
    uint64_t root;
    __asm__ volatile ("mov %%cr3, %0" : "=r"(root));
    __asm__ volatile ("mov %0, %%cr3" :: "r"(root) : "memory");
}
#else
#define VB_WRITE(s) arch_write(s)
static void vb_hex(uint64_t v) {
    const char *h = "0123456789abcdef";
    char b[19]; b[0]='0'; b[1]='x';
    for (int i = 0; i < 16; i++) b[2+i] = h[(v >> (60 - i*4)) & 0xf];
    b[18] = 0; arch_write(b);
}
#define VB_HEX(v) vb_hex(v)
static void map_mmio_range(uint64_t phys, uint64_t size) {
    (void)phys; (void)size;
}
#endif

#define VIRTIO_PCI_VENDOR     0x1AF4
#define VIRTIO_PCI_DEV_BLK_LEGACY 0x1001
#define VIRTIO_PCI_DEV_BLK_MODERN 0x1042

#define VIRTIO_PCI_CAP_COMMON 1
#define VIRTIO_PCI_CAP_NOTIFY 2
#define VIRTIO_PCI_CAP_ISR    3
#define VIRTIO_PCI_CAP_DEVICE 4

#define VIRTIO_STATUS_ACK      1
#define VIRTIO_STATUS_DRIVER   2
#define VIRTIO_STATUS_OK       4
#define VIRTIO_STATUS_FEATURES 8

#define VIRTIO_BLK_T_IN  0
#define VIRTIO_BLK_T_OUT 1

/* common cfg offsets */
#define CFG_DEVICE_FEATURE_SELECT 0
#define CFG_DEVICE_FEATURE        4
#define CFG_DRIVER_FEATURE_SELECT 8
#define CFG_DRIVER_FEATURE        12
#define CFG_MSIX_CONFIG           16
#define CFG_NUM_QUEUES            18
#define CFG_DEVICE_STATUS         20
#define CFG_CONFIG_GENERATION     21
#define CFG_QUEUE_SELECT          22
#define CFG_QUEUE_SIZE            24
#define CFG_QUEUE_MSIX_VECTOR     26
#define CFG_QUEUE_ENABLE          28
#define CFG_QUEUE_NOTIFY_OFF      30
#define CFG_QUEUE_DESC            32
#define CFG_QUEUE_DRIVER          40
#define CFG_QUEUE_DEVICE          48

#define QSZ 256

struct virtq_desc {
    uint64_t addr;
    uint32_t len;
    uint16_t flags;
    uint16_t next;
} __attribute__((packed));

struct virtq_avail {
    uint16_t flags;
    uint16_t idx;
    uint16_t ring[QSZ];
} __attribute__((packed));

struct virtq_used_elem {
    uint32_t id;
    uint32_t len;
} __attribute__((packed));

struct virtq_used {
    uint16_t flags;
    uint16_t idx;
    struct virtq_used_elem ring[QSZ];
} __attribute__((packed));

struct virtio_blk_req {
    uint32_t type;
    uint32_t reserved;
    uint64_t sector;
} __attribute__((packed));

/* Legacy may report qsz=256 → need larger ring (desc 4K + avail + used) */
static uint8_t queue_area[16384] __attribute__((aligned(4096)));
static uint8_t data_buf[512] __attribute__((aligned(16)));
static struct virtio_blk_req blk_req __attribute__((aligned(16)));
static uint8_t blk_status;

static volatile uint8_t *common_cfg;
static volatile uint8_t *notify_base;
static volatile uint8_t *device_cfg;
static uint32_t notify_off_mult;
static struct virtq_desc *desc;
static struct virtq_avail *avail;
static struct virtq_used *used;
static uint16_t used_idx;
static uint16_t q_notify_off;
static struct block_dev bdev;
static int ready;
#if defined(__x86_64__) || defined(__amd64__)
static int legacy_mode;
static void legacy_notify(void);
#endif

static uint16_t r16(volatile uint8_t *b, uint32_t off) {
    return (uint16_t)b[off] | ((uint16_t)b[off+1] << 8);
}
static uint32_t r32(volatile uint8_t *b, uint32_t off) {
    return (uint32_t)b[off] | ((uint32_t)b[off+1] << 8) |
           ((uint32_t)b[off+2] << 16) | ((uint32_t)b[off+3] << 24);
}
static uint64_t r64(volatile uint8_t *b, uint32_t off) {
    return (uint64_t)r32(b, off) | ((uint64_t)r32(b, off + 4) << 32);
}
static void w8(volatile uint8_t *b, uint32_t off, uint8_t v)  { b[off] = v; }
static void w16(volatile uint8_t *b, uint32_t off, uint16_t v) {
    b[off] = (uint8_t)(v & 0xff);
    b[off+1] = (uint8_t)((v >> 8) & 0xff);
}
static void w32(volatile uint8_t *b, uint32_t off, uint32_t v) {
    b[off] = (uint8_t)(v & 0xff);
    b[off+1] = (uint8_t)((v >> 8) & 0xff);
    b[off+2] = (uint8_t)((v >> 16) & 0xff);
    b[off+3] = (uint8_t)((v >> 24) & 0xff);
}
static void w64(volatile uint8_t *b, uint32_t off, uint64_t v) {
    w32(b, off, (uint32_t)v);
    w32(b, off + 4, (uint32_t)(v >> 32));
}

static int find_virtio_blk(uint8_t *bus, uint8_t *dev, uint8_t *fn) {
    for (uint16_t b = 0; b < 256; b++) {
        for (uint8_t d = 0; d < 32; d++) {
            for (uint8_t f = 0; f < 8; f++) {
                uint16_t ven = pci_cfg_read16((uint8_t)b, d, f, 0x00);
                if (ven == 0xffff) {
                    if (f == 0) break;
                    continue;
                }
                if (ven != VIRTIO_PCI_VENDOR) continue;
                uint16_t did = pci_cfg_read16((uint8_t)b, d, f, 0x02);
                if (did == VIRTIO_PCI_DEV_BLK_LEGACY ||
                    did == VIRTIO_PCI_DEV_BLK_MODERN) {
                    *bus = (uint8_t)b; *dev = d; *fn = f;
                    return 0;
                }
                /* Also accept by class: mass storage + SCSI (virtio-blk) */
                uint32_t classc = pci_cfg_read32((uint8_t)b, d, f, 0x08);
                uint8_t baseclass = (classc >> 24) & 0xff;
                uint8_t subclass  = (classc >> 16) & 0xff;
                if (baseclass == 0x01 && subclass == 0x00 &&
                    (did >= 0x1000 && did <= 0x10ff)) {
                    *bus = (uint8_t)b; *dev = d; *fn = f;
                    return 0;
                }
            }
        }
    }
    return -1;
}

/* Parse vendor capabilities for virtio modern layout */
static int parse_caps(uint8_t bus, uint8_t dev, uint8_t fn) {
    uint8_t status = pci_cfg_read8(bus, dev, fn, 0x06);
    if (!(status & 0x10)) return -1; /* no caps list */
    uint8_t pos = pci_cfg_read8(bus, dev, fn, 0x34);
    common_cfg = 0;
    notify_base = 0;
    device_cfg = 0;
    notify_off_mult = 0;

    while (pos && pos != 0xff) {
        uint8_t id = pci_cfg_read8(bus, dev, fn, pos);
        uint8_t next = pci_cfg_read8(bus, dev, fn, pos + 1);
        if (id == 0x09) { /* PCI_CAP_ID_VNDR */
            uint8_t cfg_type = pci_cfg_read8(bus, dev, fn, pos + 3);
            uint8_t bar = pci_cfg_read8(bus, dev, fn, pos + 4);
            uint32_t off = pci_cfg_read32(bus, dev, fn, pos + 8);
            uint32_t len = pci_cfg_read32(bus, dev, fn, pos + 12);
            (void)len;
            uint64_t bar_phys = pci_bar_addr(bus, dev, fn, bar);
            if (!bar_phys) { pos = next; continue; }
            /* Identity-map BAR so MMIO accesses do not fault */
            map_mmio_range(bar_phys, 0x200000);
            volatile uint8_t *base = (volatile uint8_t *)(uintptr_t)(bar_phys + off);
            if (cfg_type == VIRTIO_PCI_CAP_COMMON) {
                common_cfg = base;
            } else if (cfg_type == VIRTIO_PCI_CAP_NOTIFY) {
                notify_base = base;
                /* notify_off_multiplier follows the cap structure */
                notify_off_mult = pci_cfg_read32(bus, dev, fn, pos + 16);
            } else if (cfg_type == VIRTIO_PCI_CAP_DEVICE) {
                device_cfg = base;
            }
        }
        pos = next;
    }
    return (common_cfg && notify_base) ? 0 : -1;
}

static int setup_queue(void) {
    for (int i = 0; i < 4096; i++) queue_area[i] = 0;
    desc  = (struct virtq_desc *)queue_area;
    avail = (struct virtq_avail *)(queue_area + 256);
    used  = (struct virtq_used *)(queue_area + 1024);
    used_idx = 0;

    w16(common_cfg, CFG_QUEUE_SELECT, 0);
    uint16_t qsz = r16(common_cfg, CFG_QUEUE_SIZE);
    VB_WRITE("virtio-blk-pci: qsz=");
    VB_HEX(qsz);
    VB_WRITE("\n");
    if (qsz == 0) {
        /* Some devices report 0 until written; try forcing */
        w16(common_cfg, CFG_QUEUE_SIZE, QSZ);
        qsz = r16(common_cfg, CFG_QUEUE_SIZE);
    }
    if (qsz < 4) return -1;
    if (qsz > QSZ) {
        w16(common_cfg, CFG_QUEUE_SIZE, QSZ);
        qsz = QSZ;
    }
    w64(common_cfg, CFG_QUEUE_DESC,   (uint64_t)(uintptr_t)desc);
    w64(common_cfg, CFG_QUEUE_DRIVER, (uint64_t)(uintptr_t)avail);
    w64(common_cfg, CFG_QUEUE_DEVICE, (uint64_t)(uintptr_t)used);
    q_notify_off = r16(common_cfg, CFG_QUEUE_NOTIFY_OFF);
    w16(common_cfg, CFG_QUEUE_ENABLE, 1);
    return 0;
}

static void notify_queue(void) {
#if defined(__x86_64__) || defined(__amd64__)
    if (legacy_mode) {
        legacy_notify();
        return;
    }
#endif
    uint32_t off = (uint32_t)q_notify_off * notify_off_mult;
    /* write queue index to notify address */
    w16(notify_base, off, 0);
}

static int blk_xfer(int write, uint64_t sector, void *buf) {
    if (!ready) return -1;

    blk_req.type = write ? VIRTIO_BLK_T_OUT : VIRTIO_BLK_T_IN;
    blk_req.reserved = 0;
    blk_req.sector = sector;
    blk_status = 0xff;

    if (write) {
        for (int i = 0; i < 512; i++)
            data_buf[i] = ((uint8_t *)buf)[i];
    } else {
        for (int i = 0; i < 512; i++)
            data_buf[i] = 0;
    }

    /* 3 descriptors: hdr, data, status */
    desc[0].addr = (uint64_t)(uintptr_t)&blk_req;
    desc[0].len  = sizeof(blk_req);
    desc[0].flags = 1; /* NEXT */
    desc[0].next  = 1;

    desc[1].addr = (uint64_t)(uintptr_t)data_buf;
    desc[1].len  = 512;
    desc[1].flags = write ? 1 : (1 | 2); /* NEXT | WRITE(if read) */
    desc[1].next  = 2;

    desc[2].addr = (uint64_t)(uintptr_t)&blk_status;
    desc[2].len  = 1;
    desc[2].flags = 2; /* WRITE */
    desc[2].next  = 0;

    uint16_t aidx = avail->idx;
    avail->ring[aidx % QSZ] = 0;
    __asm__ volatile ("mfence" ::: "memory");
    avail->idx = aidx + 1;
    __asm__ volatile ("mfence" ::: "memory");
    notify_queue();

    /* poll used ring */
    int done = 0;
    for (int spin = 0; spin < 5000000; spin++) {
        __asm__ volatile ("mfence" ::: "memory");
        if (used->idx != used_idx) {
            used_idx = used->idx;
            done = 1;
            break;
        }
    }
    if (!done || blk_status != 0)
        return -1;

    if (!write) {
        for (int i = 0; i < 512; i++)
            ((uint8_t *)buf)[i] = data_buf[i];
    }
    return 0;
}

static int vb_read(uint64_t lba, void *buf, uint32_t nsect) {
    uint8_t *p = (uint8_t *)buf;
    for (uint32_t i = 0; i < nsect; i++) {
        if (blk_xfer(0, lba + i, p + i * 512) < 0)
            return -1;
    }
    return 0;
}

static int vb_write(uint64_t lba, const void *buf, uint32_t nsect) {
    const uint8_t *p = (const uint8_t *)buf;
    for (uint32_t i = 0; i < nsect; i++) {
        if (blk_xfer(1, lba + i, (void *)(p + i * 512)) < 0)
            return -1;
    }
    return 0;
}

#if defined(__x86_64__) || defined(__amd64__)
static inline void outw(uint16_t port, uint16_t val) {
    __asm__ volatile ("outw %0, %1" : : "a"(val), "Nd"(port));
}
static inline void outb_p(uint16_t port, uint8_t val) {
    __asm__ volatile ("outb %0, %1" : : "a"(val), "Nd"(port));
}
static inline void outl_p(uint16_t port, uint32_t val) {
    __asm__ volatile ("outl %0, %1" : : "a"(val), "Nd"(port));
}
static inline uint8_t inb_p(uint16_t port) {
    uint8_t v; __asm__ volatile ("inb %1, %0" : "=a"(v) : "Nd"(port)); return v;
}
static inline uint16_t inw_p(uint16_t port) {
    uint16_t v; __asm__ volatile ("inw %1, %0" : "=a"(v) : "Nd"(port)); return v;
}
static inline uint32_t inl_p(uint16_t port) {
    uint32_t v; __asm__ volatile ("inl %1, %0" : "=a"(v) : "Nd"(port)); return v;
}

/* Legacy virtio-pci IO-BAR driver (QEMU disable-modern=on) */
static uint16_t legacy_iobase;

static void legacy_notify(void) {
    outw(legacy_iobase + 16, 0); /* queue notify sel 0 */
}

static int legacy_init(uint8_t bus, uint8_t dev, uint8_t fn) {
    uint32_t bar0 = pci_cfg_read32(bus, dev, fn, 0x10);
    if (!(bar0 & 1))
        return -1; /* not IO BAR */
    legacy_iobase = (uint16_t)(bar0 & 0xFFFC);
    if (!legacy_iobase)
        return -1;

    pci_enable_bus_master(bus, dev, fn);
    /* Also enable IO space */
    uint16_t cmd = pci_cfg_read16(bus, dev, fn, 0x04);
    cmd |= 0x05; /* IO + Bus Master */
    pci_cfg_write16(bus, dev, fn, 0x04, cmd);

    /* reset */
    outb_p(legacy_iobase + 18, 0);
    for (volatile int i = 0; i < 100000; i++)
        ;
    outb_p(legacy_iobase + 18, VIRTIO_STATUS_ACK);
    outb_p(legacy_iobase + 18, VIRTIO_STATUS_ACK | VIRTIO_STATUS_DRIVER);

    /* features: accept none */
    (void)inl_p(legacy_iobase + 0);
    outl_p(legacy_iobase + 4, 0);
    outb_p(legacy_iobase + 18,
           VIRTIO_STATUS_ACK | VIRTIO_STATUS_DRIVER | VIRTIO_STATUS_FEATURES);

    /* queue 0 — standard legacy vring layout in one page */
    for (int i = 0; i < 4096; i++) queue_area[i] = 0;
    desc  = (struct virtq_desc *)queue_area;
    avail = (struct virtq_avail *)(queue_area + QSZ * 16);
    /* used ring at 2KiB offset (aligned) */
    /* desc=4K, avail at 4K, used at 8K (page-aligned) */
    used  = (struct virtq_used *)(queue_area + 8192);
    used_idx = 0;

    outw(legacy_iobase + 14, 0); /* queue sel */
    uint16_t qsz = inw_p(legacy_iobase + 12);
    VB_WRITE("virtio-blk-pci: legacy qsz=");
    VB_HEX(qsz);
    VB_WRITE("\n");
    if (qsz < 4) return -1;
    if (qsz > QSZ) qsz = QSZ;
    /* PFN = phys / 4096 (guest page size 4K) */
    uint32_t pfn = (uint32_t)((uint64_t)(uintptr_t)queue_area >> 12);
    outl_p(legacy_iobase + 8, pfn);

    outb_p(legacy_iobase + 18,
           VIRTIO_STATUS_ACK | VIRTIO_STATUS_DRIVER |
           VIRTIO_STATUS_FEATURES | VIRTIO_STATUS_OK);

    uint32_t cap_lo = inl_p(legacy_iobase + 20);
    uint32_t cap_hi = inl_p(legacy_iobase + 24);
    uint64_t cap = (uint64_t)cap_lo | ((uint64_t)cap_hi << 32);
    if (!cap) cap = 8192;

    bdev.present = 1;
    bdev.nsectors = cap;
    bdev.name[0]='v'; bdev.name[1]='i'; bdev.name[2]='r'; bdev.name[3]='t';
    bdev.name[4]='i'; bdev.name[5]='o'; bdev.name[6]='-'; bdev.name[7]='b';
    bdev.name[8]='l'; bdev.name[9]='k'; bdev.name[10]='-'; bdev.name[11]='p';
    bdev.name[12]='c'; bdev.name[13]='i'; bdev.name[14]=0;
    bdev.read = vb_read;
    bdev.write = vb_write;
    legacy_mode = 1;
    ready = 1;

    VB_WRITE("virtio-blk-pci: legacy IO @");
    VB_HEX(legacy_iobase);
    VB_WRITE(" sectors=");
    VB_HEX(cap);
    VB_WRITE("\n");
    return 0;
}
#endif

int virtio_blk_pci_init(void) {
    ready = 0;
    bdev.present = 0;
#if defined(__x86_64__) || defined(__amd64__)
    legacy_mode = 0;
#endif

#if !(defined(__x86_64__) || defined(__amd64__))
    return -1;
#else
    uint8_t bus, dev, fn;
    if (find_virtio_blk(&bus, &dev, &fn) < 0) {
        VB_WRITE("virtio-blk-pci: not found\n");
        return -1;
    }
    VB_WRITE("virtio-blk-pci: at ");
    VB_HEX(((uint64_t)bus << 16) | ((uint64_t)dev << 8) | fn);
    VB_WRITE("\n");

    pci_enable_bus_master(bus, dev, fn);

    /* Prefer legacy IO (works with disable-modern=on) */
    if (legacy_init(bus, dev, fn) == 0)
        return 0;

    if (parse_caps(bus, dev, fn) < 0) {
        VB_WRITE("virtio-blk-pci: no modern caps\n");
        return -1;
    }

    /* reset */
    w8(common_cfg, CFG_DEVICE_STATUS, 0);
    for (volatile int i = 0; i < 100000; i++)
        ;
    w8(common_cfg, CFG_DEVICE_STATUS, VIRTIO_STATUS_ACK);
    w8(common_cfg, CFG_DEVICE_STATUS,
       VIRTIO_STATUS_ACK | VIRTIO_STATUS_DRIVER);

    /*
     * Feature negotiation:
     * page 0: leave 0 (no blk features required for basic R/W)
     * page 1: accept VIRTIO_F_VERSION_1 (bit 0 of page 1 = feature 32)
     */
    w32(common_cfg, CFG_DEVICE_FEATURE_SELECT, 0);
    (void)r32(common_cfg, CFG_DEVICE_FEATURE);
    w32(common_cfg, CFG_DRIVER_FEATURE_SELECT, 0);
    w32(common_cfg, CFG_DRIVER_FEATURE, 0);

    w32(common_cfg, CFG_DEVICE_FEATURE_SELECT, 1);
    uint32_t f1 = r32(common_cfg, CFG_DEVICE_FEATURE);
    w32(common_cfg, CFG_DRIVER_FEATURE_SELECT, 1);
    w32(common_cfg, CFG_DRIVER_FEATURE, f1 & 1u); /* VERSION_1 if offered */

    w8(common_cfg, CFG_DEVICE_STATUS,
       VIRTIO_STATUS_ACK | VIRTIO_STATUS_DRIVER | VIRTIO_STATUS_FEATURES);
    /* Device may set FAILED if features rejected */
    {
        uint8_t st = common_cfg[CFG_DEVICE_STATUS];
        if (st & 128) {
            VB_WRITE("virtio-blk-pci: FEATURES_OK rejected\n");
            return -1;
        }
    }

    if (setup_queue() < 0) {
        VB_WRITE("virtio-blk-pci: queue setup failed\n");
        return -1;
    }

    w8(common_cfg, CFG_DEVICE_STATUS,
       VIRTIO_STATUS_ACK | VIRTIO_STATUS_DRIVER |
       VIRTIO_STATUS_FEATURES | VIRTIO_STATUS_OK);

    uint64_t cap = 2048; /* default 1 MiB */
    if (device_cfg)
        cap = r64(device_cfg, 0);
    if (!cap) cap = 2048;

    bdev.present = 1;
    bdev.nsectors = cap;
    bdev.name[0]='v'; bdev.name[1]='i'; bdev.name[2]='r'; bdev.name[3]='t';
    bdev.name[4]='i'; bdev.name[5]='o'; bdev.name[6]='-'; bdev.name[7]='b';
    bdev.name[8]='l'; bdev.name[9]='k'; bdev.name[10]='-'; bdev.name[11]='p';
    bdev.name[12]='c'; bdev.name[13]='i'; bdev.name[14]=0;
    bdev.read = vb_read;
    bdev.write = vb_write;
    ready = 1;

    VB_WRITE("virtio-blk-pci: OK sectors=");
    VB_HEX(cap);
    VB_WRITE("\n");
    return 0;
#endif
}

struct block_dev *virtio_blk_pci_dev(void) {
    return ready ? &bdev : 0;
}
