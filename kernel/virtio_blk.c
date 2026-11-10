/*
 * Minimal virtio-mmio block driver for QEMU virt (aarch64 / riscv64).
 * Supports legacy virtio-mmio (magic 0x74726976, version 1).
 */
#include "include/block.h"
#include "include/arch_hal.h"
#include <stdint.h>

#define VIRTIO_MMIO_MAGIC      0x000
#define VIRTIO_MMIO_VERSION    0x004
#define VIRTIO_MMIO_DEVICE_ID  0x008
#define VIRTIO_MMIO_VENDOR_ID  0x00c
#define VIRTIO_MMIO_DEV_FEAT   0x010
#define VIRTIO_MMIO_DEV_FEAT_S 0x014
#define VIRTIO_MMIO_DRV_FEAT   0x020
#define VIRTIO_MMIO_DRV_FEAT_S 0x024
#define VIRTIO_MMIO_GUEST_PAGE 0x028
#define VIRTIO_MMIO_Q_SEL      0x030
#define VIRTIO_MMIO_Q_NUM_MAX  0x034
#define VIRTIO_MMIO_Q_NUM      0x038
#define VIRTIO_MMIO_Q_ALIGN    0x03c
#define VIRTIO_MMIO_Q_PFN      0x040
#define VIRTIO_MMIO_Q_READY    0x044
#define VIRTIO_MMIO_Q_NOTIFY   0x050
#define VIRTIO_MMIO_INT_STATUS 0x060
#define VIRTIO_MMIO_INT_ACK    0x064
#define VIRTIO_MMIO_STATUS     0x070
#define VIRTIO_MMIO_CONFIG     0x100

#define VIRTIO_STATUS_ACK      1
#define VIRTIO_STATUS_DRIVER   2
#define VIRTIO_STATUS_OK       4
#define VIRTIO_STATUS_FEATURES 8

#define VIRTIO_BLK_T_IN   0
#define VIRTIO_BLK_T_OUT  1
#define VIRTIO_BLK_S_OK   0

/* QEMU virt virtio-mmio bases */
#if defined(__aarch64__)
#define VIRTIO_MMIO_BASE 0x0a000000UL
#define VIRTIO_MMIO_SIZE 0x200
#define VIRTIO_MMIO_COUNT 32
#elif defined(__riscv) || defined(__riscv__)
#define VIRTIO_MMIO_BASE 0x10001000UL
#define VIRTIO_MMIO_SIZE 0x1000
#define VIRTIO_MMIO_COUNT 8
#else
#define VIRTIO_MMIO_BASE 0
#define VIRTIO_MMIO_SIZE 0
#define VIRTIO_MMIO_COUNT 0
#endif

struct virtq_desc {
    uint64_t addr;
    uint32_t len;
    uint16_t flags;
    uint16_t next;
} __attribute__((packed));

struct virtq_avail {
    uint16_t flags;
    uint16_t idx;
    uint16_t ring[8];
} __attribute__((packed));

struct virtq_used_elem {
    uint32_t id;
    uint32_t len;
} __attribute__((packed));

struct virtq_used {
    uint16_t flags;
    uint16_t idx;
    struct virtq_used_elem ring[8];
} __attribute__((packed));

struct virtio_blk_req {
    uint32_t type;
    uint32_t reserved;
    uint64_t sector;
} __attribute__((packed));

/* DMA-ish buffers in BSS (identity-mapped on early ports) */
static uint8_t queue_area[4096] __attribute__((aligned(4096)));
static uint8_t data_buf[512] __attribute__((aligned(16)));
static struct virtio_blk_req blk_req __attribute__((aligned(16)));
static uint8_t blk_status;

static volatile uint8_t *mmio;
static struct virtq_desc *desc;
static struct virtq_avail *avail;
static struct virtq_used *used;
static uint16_t used_idx;
static struct block_dev bdev;
static int ready;

static uint32_t mmio_r(uint32_t off) {
    return *(volatile uint32_t *)(mmio + off);
}
static void mmio_w(uint32_t off, uint32_t v) {
    *(volatile uint32_t *)(mmio + off) = v;
}

static int virtio_queue_setup(void) {
    uint32_t version = mmio_r(VIRTIO_MMIO_VERSION);
    mmio_w(VIRTIO_MMIO_Q_SEL, 0);
    uint32_t qmax = mmio_r(VIRTIO_MMIO_Q_NUM_MAX);
    if (qmax < 4) return -1;
    uint32_t qnum = 8;
    if (qnum > qmax) qnum = qmax;
    mmio_w(VIRTIO_MMIO_Q_NUM, qnum);

    for (int i = 0; i < 4096; i++)
        queue_area[i] = 0;
    desc = (struct virtq_desc *)queue_area;
    avail = (struct virtq_avail *)(queue_area + 128);
    used = (struct virtq_used *)(queue_area + 1024);
    used_idx = 0;

    uint64_t qaddr = (uint64_t)(uintptr_t)queue_area;
    if (version >= 2) {
        /* modern virtio-mmio */
        uint64_t desc_a = qaddr;
        uint64_t avail_a = qaddr + 128;
        uint64_t used_a = qaddr + 1024;
        mmio_w(0x080, (uint32_t)desc_a);
        mmio_w(0x084, (uint32_t)(desc_a >> 32));
        mmio_w(0x090, (uint32_t)avail_a);
        mmio_w(0x094, (uint32_t)(avail_a >> 32));
        mmio_w(0x0a0, (uint32_t)used_a);
        mmio_w(0x0a4, (uint32_t)(used_a >> 32));
        mmio_w(VIRTIO_MMIO_Q_READY, 1);
    } else {
        mmio_w(VIRTIO_MMIO_GUEST_PAGE, 4096);
        mmio_w(VIRTIO_MMIO_Q_ALIGN, 4096);
        mmio_w(VIRTIO_MMIO_Q_PFN, (uint32_t)(qaddr / 4096));
    }
    return 0;
}

static int virtio_blk_xfer(int write, uint64_t lba, void *buf, uint32_t nsect) {
    if (!ready || nsect != 1) return -1;

    blk_req.type = write ? VIRTIO_BLK_T_OUT : VIRTIO_BLK_T_IN;
    blk_req.reserved = 0;
    blk_req.sector = lba;
    blk_status = 0xff;

    if (write) {
        for (int i = 0; i < 512; i++)
            data_buf[i] = ((uint8_t *)buf)[i];
    }

    /* 3 descriptors: hdr, data, status */
    desc[0].addr = (uint64_t)(uintptr_t)&blk_req;
    desc[0].len = 16;
    desc[0].flags = 1; /* NEXT */
    desc[0].next = 1;

    desc[1].addr = (uint64_t)(uintptr_t)data_buf;
    desc[1].len = 512;
    desc[1].flags = write ? 1 : (1 | 2); /* NEXT | WRITE(device writes) */
    desc[1].next = 2;

    desc[2].addr = (uint64_t)(uintptr_t)&blk_status;
    desc[2].len = 1;
    desc[2].flags = 2; /* device writes status */
    desc[2].next = 0;

    uint16_t aidx = avail->idx;
    avail->ring[aidx % 8] = 0;
    __asm__ volatile ("" ::: "memory");
    avail->idx = aidx + 1;
    __asm__ volatile ("" ::: "memory");
    mmio_w(VIRTIO_MMIO_Q_NOTIFY, 0);

    /* poll used ring */
    for (volatile int spin = 0; spin < 1000000; spin++) {
        __asm__ volatile ("" ::: "memory");
        if (used->idx != used_idx) {
            used_idx = used->idx;
            break;
        }
    }
    if (blk_status != VIRTIO_BLK_S_OK)
        return -1;
    if (!write) {
        for (int i = 0; i < 512; i++)
            ((uint8_t *)buf)[i] = data_buf[i];
    }
    return 0;
}

static int vb_read(uint64_t lba, void *buf, uint32_t nsect) {
    for (uint32_t i = 0; i < nsect; i++)
        if (virtio_blk_xfer(0, lba + i, (uint8_t *)buf + i * 512, 1))
            return -1;
    return 0;
}
static int vb_write(uint64_t lba, const void *buf, uint32_t nsect) {
    for (uint32_t i = 0; i < nsect; i++)
        if (virtio_blk_xfer(1, lba + i, (void *)((const uint8_t *)buf + i * 512), 1))
            return -1;
    return 0;
}

static int __attribute__((unused)) probe_one(uint64_t base) {
    mmio = (volatile uint8_t *)base;
    if (mmio_r(VIRTIO_MMIO_MAGIC) != 0x74726976)
        return -1;
    if (mmio_r(VIRTIO_MMIO_DEVICE_ID) != 2) /* block */
        return -1;

    mmio_w(VIRTIO_MMIO_STATUS, 0);
    mmio_w(VIRTIO_MMIO_STATUS, VIRTIO_STATUS_ACK);
    mmio_w(VIRTIO_MMIO_STATUS, VIRTIO_STATUS_ACK | VIRTIO_STATUS_DRIVER);

    /* Accept no optional features */
    mmio_w(VIRTIO_MMIO_DEV_FEAT_S, 0);
    uint32_t feats = mmio_r(VIRTIO_MMIO_DEV_FEAT);
    (void)feats;
    mmio_w(VIRTIO_MMIO_DRV_FEAT_S, 0);
    mmio_w(VIRTIO_MMIO_DRV_FEAT, 0);
    mmio_w(VIRTIO_MMIO_STATUS, VIRTIO_STATUS_ACK | VIRTIO_STATUS_DRIVER | VIRTIO_STATUS_FEATURES);

    if (virtio_queue_setup() < 0)
        return -1;

    mmio_w(VIRTIO_MMIO_STATUS,
           VIRTIO_STATUS_ACK | VIRTIO_STATUS_DRIVER | VIRTIO_STATUS_FEATURES | VIRTIO_STATUS_OK);

    /* capacity from config (sectors) */
    uint64_t cap = *(volatile uint64_t *)(mmio + VIRTIO_MMIO_CONFIG);
    if (!cap) cap = 2048; /* 1 MiB fallback */

    bdev.present = 1;
    bdev.nsectors = cap;
    bdev.name[0]='v'; bdev.name[1]='i'; bdev.name[2]='r'; bdev.name[3]='t';
    bdev.name[4]='i'; bdev.name[5]='o'; bdev.name[6]='-'; bdev.name[7]='b';
    bdev.name[8]='l'; bdev.name[9]='k'; bdev.name[10]=0;
    bdev.read = vb_read;
    bdev.write = vb_write;
    ready = 1;
    return 0;
}

int virtio_blk_init(void) {
    ready = 0;
    bdev.present = 0;
#if VIRTIO_MMIO_COUNT == 0
    return -1;
#else
    for (int i = 0; i < VIRTIO_MMIO_COUNT; i++) {
        uint64_t base = VIRTIO_MMIO_BASE + (uint64_t)i * VIRTIO_MMIO_SIZE;
        if (probe_one(base) == 0)
            return 0;
    }
    return -1;
#endif
}

struct block_dev *virtio_blk_dev(void) {
    return ready ? &bdev : 0;
}
