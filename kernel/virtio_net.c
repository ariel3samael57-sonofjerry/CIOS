/*
 * virtio-mmio net — TX + RX (fixed)
 * Queue 0 = RX, Queue 1 = TX
 * RX: one descriptor per buffer (virtio_net_hdr + ethernet frame)
 */
#include "include/net.h"
#include "include/arch_hal.h"
#include <stdint.h>

#define REG_MAGIC      0x000
#define REG_VERSION    0x004
#define REG_DEVICE_ID  0x008
#define REG_DEV_FEAT   0x010
#define REG_DEV_FEAT_S 0x014
#define REG_DRV_FEAT   0x020
#define REG_DRV_FEAT_S 0x024
#define REG_GUEST_PAGE 0x028
#define REG_Q_SEL      0x030
#define REG_Q_NUM_MAX  0x034
#define REG_Q_NUM      0x038
#define REG_Q_ALIGN    0x03c
#define REG_Q_PFN      0x040
#define REG_Q_READY    0x044
#define REG_Q_NOTIFY   0x050
#define REG_INT_STATUS 0x060
#define REG_INT_ACK    0x064
#define REG_STATUS     0x070
#define REG_CONFIG     0x100

/* modern virtio-mmio queue address regs */
#define REG_Q_DESC_LO  0x080
#define REG_Q_DESC_HI  0x084
#define REG_Q_AVAIL_LO 0x090
#define REG_Q_AVAIL_HI 0x094
#define REG_Q_USED_LO  0x0a0
#define REG_Q_USED_HI  0x0a4

#define ST_ACK      1
#define ST_DRIVER   2
#define ST_OK       4
#define ST_FEATURES 8
#define ST_FAILED   128

#define DESC_NEXT   1
#define DESC_WRITE  2

#if defined(__aarch64__)
#define MMIO_BASE  0x0a000000UL
#define MMIO_STRIDE 0x200
#define MMIO_COUNT 32
#elif defined(__riscv) || defined(__riscv__)
#define MMIO_BASE  0x10001000UL
#define MMIO_STRIDE 0x1000
#define MMIO_COUNT 8
#else
#define MMIO_BASE  0
#define MMIO_STRIDE 0
#define MMIO_COUNT 0
#endif

#define QSZ 16
#define RX_BUF_SIZE 1536

struct desc {
    uint64_t addr;
    uint32_t len;
    uint16_t flags;
    uint16_t next;
} __attribute__((packed));

struct avail {
    uint16_t flags;
    uint16_t idx;
    uint16_t ring[QSZ];
    /* no used_event for simplicity */
} __attribute__((packed));

struct used_elem {
    uint32_t id;
    uint32_t len;
} __attribute__((packed));

struct used {
    uint16_t flags;
    uint16_t idx;
    struct used_elem ring[QSZ];
} __attribute__((packed));

struct net_hdr {
    uint8_t  flags;
    uint8_t  gso_type;
    uint16_t hdr_len;
    uint16_t gso_size;
    uint16_t csum_start;
    uint16_t csum_offset;
} __attribute__((packed));

struct vq {
    /* contiguous DMA area */
    uint8_t mem[8192] __attribute__((aligned(4096)));
    struct desc  *desc;
    struct avail *avail;
    struct used  *used;
    uint16_t last_used;
    int qnum;
};

static volatile uint8_t *mmio;
static struct vq rxq, txq;
static uint8_t rx_bufs[QSZ][RX_BUF_SIZE] __attribute__((aligned(16)));
static uint8_t tx_frame[2048] __attribute__((aligned(16)));
static struct net_hdr tx_hdr __attribute__((aligned(16)));
static uint8_t last_rx[RX_BUF_SIZE];
static uint32_t last_rx_len;
static uint8_t mac[6];
static int ready;
static uint64_t tx_count, rx_count;
static uint32_t dev_version;

static inline uint32_t rr(uint32_t off) {
    return *(volatile uint32_t *)(mmio + off);
}
static inline void wr(uint32_t off, uint32_t v) {
    *(volatile uint32_t *)(mmio + off) = v;
}
static inline void mb(void) {
    __asm__ volatile ("" ::: "memory");
}

static void vq_init_layout(struct vq *q) {
    for (unsigned i = 0; i < sizeof(q->mem); i++)
        q->mem[i] = 0;
    q->desc  = (struct desc *)(q->mem);
    q->avail = (struct avail *)(q->mem + QSZ * 16);
    /* used ring at 4096 for alignment */
    q->used  = (struct used *)(q->mem + 4096);
    q->last_used = 0;
    q->qnum = QSZ;
}

static int vq_bind(struct vq *q, int sel) {
    wr(REG_Q_SEL, (uint32_t)sel);
    uint32_t max = rr(REG_Q_NUM_MAX);
    if (max < 4) return -1;
    uint32_t num = QSZ;
    if (num > max) num = max;
    wr(REG_Q_NUM, num);
    q->qnum = (int)num;
    vq_init_layout(q);

    uint64_t da = (uint64_t)(uintptr_t)q->desc;
    uint64_t aa = (uint64_t)(uintptr_t)q->avail;
    uint64_t ua = (uint64_t)(uintptr_t)q->used;

    if (dev_version >= 2) {
        wr(REG_Q_DESC_LO,  (uint32_t)da);
        wr(REG_Q_DESC_HI,  (uint32_t)(da >> 32));
        wr(REG_Q_AVAIL_LO, (uint32_t)aa);
        wr(REG_Q_AVAIL_HI, (uint32_t)(aa >> 32));
        wr(REG_Q_USED_LO,  (uint32_t)ua);
        wr(REG_Q_USED_HI,  (uint32_t)(ua >> 32));
        wr(REG_Q_READY, 1);
        if (!(rr(REG_Q_READY) & 1))
            return -1;
    } else {
        /* legacy: whole page PFN — desc/avail/used must be in one page */
        wr(REG_GUEST_PAGE, 4096);
        wr(REG_Q_ALIGN, 4096);
        wr(REG_Q_PFN, (uint32_t)(da / 4096));
    }
    return 0;
}

static void rx_post_one(int i) {
    /* Single buffer: first 10 bytes = net_hdr, rest = ethernet frame */
    for (int j = 0; j < 10; j++)
        rx_bufs[i][j] = 0;

    rxq.desc[i].addr  = (uint64_t)(uintptr_t)rx_bufs[i];
    rxq.desc[i].len   = RX_BUF_SIZE;
    rxq.desc[i].flags = DESC_WRITE;
    rxq.desc[i].next  = 0;

    uint16_t aidx = rxq.avail->idx;
    rxq.avail->ring[aidx % (uint16_t)rxq.qnum] = (uint16_t)i;
    mb();
    rxq.avail->idx = aidx + 1;
    mb();
}

static void rx_refill_all(void) {
    for (int i = 0; i < rxq.qnum; i++)
        rx_post_one(i);
    wr(REG_Q_SEL, 0);
    wr(REG_Q_NOTIFY, 0);
}

static int __attribute__((unused)) probe_at(uint64_t base) {
    mmio = (volatile uint8_t *)(uintptr_t)base;
    if (rr(REG_MAGIC) != 0x74726976)
        return -1;
    if (rr(REG_DEVICE_ID) != 1)
        return -1;

    dev_version = rr(REG_VERSION);

    /* reset */
    wr(REG_STATUS, 0);
    wr(REG_STATUS, ST_ACK);
    wr(REG_STATUS, ST_ACK | ST_DRIVER);

    /* features: only MAC */
    wr(REG_DEV_FEAT_S, 0);
    uint32_t hf = rr(REG_DEV_FEAT);
    uint32_t gf = hf & (1u << 5);
    wr(REG_DRV_FEAT_S, 0);
    wr(REG_DRV_FEAT, gf);
    /* high features = 0 */
    wr(REG_DEV_FEAT_S, 1);
    (void)rr(REG_DEV_FEAT);
    wr(REG_DRV_FEAT_S, 1);
    wr(REG_DRV_FEAT, 0);

    wr(REG_STATUS, ST_ACK | ST_DRIVER | ST_FEATURES);
    if (!(rr(REG_STATUS) & ST_FEATURES)) {
        wr(REG_STATUS, ST_FAILED);
        return -1;
    }

    if (vq_bind(&rxq, 0) < 0) return -1;
    if (vq_bind(&txq, 1) < 0) return -1;

    /* Post RX buffers BEFORE DRIVER_OK */
    rx_refill_all();

    wr(REG_STATUS, ST_ACK | ST_DRIVER | ST_FEATURES | ST_OK);

    for (int i = 0; i < 6; i++)
        mac[i] = mmio[REG_CONFIG + i];

    /* notify RX again after OK */
    wr(REG_Q_SEL, 0);
    wr(REG_Q_NOTIFY, 0);

    ready = 1;
    tx_count = rx_count = 0;
    last_rx_len = 0;
    return 0;
}

int virtio_net_init(void) {
    ready = 0;
#if MMIO_COUNT == 0
    return -1;
#else
    for (int i = 0; i < MMIO_COUNT; i++) {
        if (probe_at(MMIO_BASE + (uint64_t)i * MMIO_STRIDE) == 0)
            return 0;
    }
    return -1;
#endif
}

int virtio_net_send(const void *frame, uint32_t len) {
    if (!ready || !frame || len < 14 || len > 1514)
        return -1;

    for (int i = 0; i < 10; i++)
        ((uint8_t *)&tx_hdr)[i] = 0;
    for (uint32_t i = 0; i < len; i++)
        tx_frame[i] = ((const uint8_t *)frame)[i];

    /* desc 0: hdr, desc 1: packet */
    txq.desc[0].addr  = (uint64_t)(uintptr_t)&tx_hdr;
    txq.desc[0].len   = 10;
    txq.desc[0].flags = DESC_NEXT;
    txq.desc[0].next  = 1;
    txq.desc[1].addr  = (uint64_t)(uintptr_t)tx_frame;
    txq.desc[1].len   = len;
    txq.desc[1].flags = 0;
    txq.desc[1].next  = 0;

    uint16_t aidx = txq.avail->idx;
    txq.avail->ring[aidx % (uint16_t)txq.qnum] = 0;
    mb();
    txq.avail->idx = aidx + 1;
    mb();
    wr(REG_Q_SEL, 1);
    wr(REG_Q_NOTIFY, 1);

    for (volatile int s = 0; s < 500000; s++) {
        mb();
        if (txq.used->idx != txq.last_used) {
            txq.last_used = txq.used->idx;
            break;
        }
    }
    tx_count++;
    return 0;
}

int virtio_net_poll(void *out, uint32_t max) {
    if (!ready) return 0;

    mb();
    uint16_t uid = rxq.used->idx;
    if (uid == rxq.last_used)
        return 0;

    uint16_t slot = rxq.last_used % (uint16_t)rxq.qnum;
    uint32_t id  = rxq.used->ring[slot].id;
    uint32_t tot = rxq.used->ring[slot].len;
    rxq.last_used++;

    if (id >= (uint32_t)rxq.qnum)
        id = id % (uint32_t)rxq.qnum;

    /* tot includes virtio_net_hdr (10 bytes) at start of buffer */
    uint32_t payload = (tot > 10) ? (tot - 10) : 0;
    if (payload > max) payload = max;
    if (payload > RX_BUF_SIZE - 10) payload = RX_BUF_SIZE - 10;

    for (uint32_t i = 0; i < payload; i++)
        ((uint8_t *)out)[i] = rx_bufs[id][10 + i];

    last_rx_len = payload;
    for (uint32_t i = 0; i < payload; i++)
        last_rx[i] = rx_bufs[id][10 + i];

    rx_count++;
    rx_post_one((int)id);
    wr(REG_Q_SEL, 0);
    wr(REG_Q_NOTIFY, 0);
    return (int)payload;
}

int virtio_net_drain(int max_pkts) {
    uint8_t tmp[RX_BUF_SIZE];
    int n = 0;
    for (int i = 0; i < max_pkts; i++) {
        if (virtio_net_poll(tmp, sizeof(tmp)) <= 0)
            break;
        n++;
    }
    return n;
}

void virtio_net_mac(uint8_t out[6]) {
    for (int i = 0; i < 6; i++) out[i] = mac[i];
}
int virtio_net_ready(void) { return ready; }
uint64_t virtio_net_tx_count(void) { return tx_count; }
uint64_t virtio_net_rx_count(void) { return rx_count; }
uint32_t virtio_net_last_rx_len(void) { return last_rx_len; }
const uint8_t *virtio_net_last_rx(void) { return last_rx; }

/* debug: expose used idx */
uint16_t virtio_net_rx_used_idx(void) {
    if (!ready) return 0;
    mb();
    return rxq.used->idx;
}
