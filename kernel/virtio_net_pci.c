/*
 * virtio-net via legacy virtio-pci IO-BAR (x86_64 / QEMU virtio-net-pci).
 * Prefer: -device virtio-net-pci,netdev=n0,disable-modern=on
 */
#include "include/net.h"
#include "include/pci.h"
#include "include/arch_hal.h"
#include <stdint.h>

#if defined(__x86_64__) || defined(__amd64__)
#include "include/kernel.h"
#define NW(s) console_write(s)
#define NH(v) console_write_hex(v)
#else
#define NW(s) arch_write(s)
static void nh(uint64_t v) {
    const char *h = "0123456789abcdef";
    char b[19]; b[0]='0'; b[1]='x';
    for (int i = 0; i < 16; i++) b[2+i] = h[(v >> (60 - i*4)) & 0xf];
    b[18] = 0; arch_write(b);
}
#define NH(v) nh(v)
#endif

#define VIRTIO_PCI_VENDOR 0x1AF4
#define VIRTIO_NET_LEGACY 0x1000
#define VIRTIO_NET_MODERN 0x1041

#define ST_ACK 1
#define ST_DRIVER 2
#define ST_OK 4
#define ST_FEATURES 8

#define QSZ 16
#define RX_BUF_SIZE 1536
#define DESC_NEXT 1
#define DESC_WRITE 2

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
    uint8_t flags, gso_type;
    uint16_t hdr_len, gso_size, csum_start, csum_offset;
} __attribute__((packed));

/* Two pages: RX queue + TX queue */
static uint8_t rx_mem[8192] __attribute__((aligned(4096)));
static uint8_t tx_mem[8192] __attribute__((aligned(4096)));
static uint8_t rx_bufs[QSZ][RX_BUF_SIZE] __attribute__((aligned(16)));
static uint8_t tx_frame[2048] __attribute__((aligned(16)));
static struct net_hdr tx_hdr __attribute__((aligned(16)));
static uint8_t last_rx[RX_BUF_SIZE];
static uint32_t last_rx_len;
static uint8_t mac[6];
static int ready;
static uint64_t tx_count, rx_count;

static struct desc *rx_desc, *tx_desc;
static volatile struct avail *rx_avail, *tx_avail;
static volatile struct used *rx_used, *tx_used;
static uint16_t rx_last_used, tx_last_used;
static uint16_t iobase;

#if defined(__x86_64__) || defined(__amd64__)
static inline void outb(uint16_t p, uint8_t v) {
    __asm__ volatile ("outb %0, %1" :: "a"(v), "Nd"(p));
}
static inline void outw(uint16_t p, uint16_t v) {
    __asm__ volatile ("outw %0, %1" :: "a"(v), "Nd"(p));
}
static inline void outl(uint16_t p, uint32_t v) {
    __asm__ volatile ("outl %0, %1" :: "a"(v), "Nd"(p));
}
static inline uint8_t inb(uint16_t p) {
    uint8_t v; __asm__ volatile ("inb %1, %0" : "=a"(v) : "Nd"(p)); return v;
}
static inline uint16_t inw(uint16_t p) {
    uint16_t v; __asm__ volatile ("inw %1, %0" : "=a"(v) : "Nd"(p)); return v;
}
static inline uint32_t inl(uint16_t p) {
    uint32_t v; __asm__ volatile ("inl %1, %0" : "=a"(v) : "Nd"(p)); return v;
}
static inline void mb(void) { __asm__ volatile ("" ::: "memory"); }
#else
static inline void outb(uint16_t p, uint8_t v) { (void)p;(void)v; }
static inline void outw(uint16_t p, uint16_t v) { (void)p;(void)v; }
static inline void outl(uint16_t p, uint32_t v) { (void)p;(void)v; }
static inline uint8_t inb(uint16_t p) { (void)p; return 0; }
static inline uint16_t inw(uint16_t p) { (void)p; return 0; }
static inline uint32_t inl(uint16_t p) { (void)p; return 0; }
static inline void mb(void) {}
#endif

static int find_net(uint8_t *bus, uint8_t *dev, uint8_t *fn) {
#if !(defined(__x86_64__) || defined(__amd64__))
    (void)bus; (void)dev; (void)fn; return -1;
#else
    for (uint16_t b = 0; b < 256; b++) {
        for (uint8_t d = 0; d < 32; d++) {
            for (uint8_t f = 0; f < 8; f++) {
                uint16_t ven = pci_cfg_read16((uint8_t)b, d, f, 0);
                if (ven == 0xffff) { if (f == 0) break; continue; }
                if (ven != VIRTIO_PCI_VENDOR) continue;
                uint16_t did = pci_cfg_read16((uint8_t)b, d, f, 2);
                if (did == VIRTIO_NET_LEGACY || did == VIRTIO_NET_MODERN) {
                    *bus = (uint8_t)b; *dev = d; *fn = f;
                    return 0;
                }
            }
        }
    }
    return -1;
#endif
}

static void rx_post(int i) {
    for (int j = 0; j < 10; j++) rx_bufs[i][j] = 0;
    rx_desc[i].addr = (uint64_t)(uintptr_t)rx_bufs[i];
    rx_desc[i].len = RX_BUF_SIZE;
    rx_desc[i].flags = DESC_WRITE;
    rx_desc[i].next = 0;
    uint16_t a = rx_avail->idx;
    rx_avail->ring[a % QSZ] = (uint16_t)i;
    mb();
    rx_avail->idx = a + 1;
    mb();
}

int virtio_net_pci_init(void) {
    ready = 0;
#if !(defined(__x86_64__) || defined(__amd64__))
    return -1;
#else
    uint8_t bus, dev, fn;
    if (find_net(&bus, &dev, &fn) < 0) {
        NW("virtio-net-pci: not found\n");
        return -1;
    }
    uint32_t bar0 = pci_cfg_read32(bus, dev, fn, 0x10);
    if (!(bar0 & 1)) {
        NW("virtio-net-pci: BAR0 not IO (need disable-modern=on)\n");
        return -1;
    }
    iobase = (uint16_t)(bar0 & 0xFFFC);
    pci_enable_bus_master(bus, dev, fn);
    uint16_t cmd = pci_cfg_read16(bus, dev, fn, 4);
    cmd |= 0x05;
    pci_cfg_write16(bus, dev, fn, 4, cmd);

    /* reset + ack */
    outb(iobase + 18, 0);
    for (volatile int i = 0; i < 100000; i++) ;
    outb(iobase + 18, ST_ACK);
    outb(iobase + 18, ST_ACK | ST_DRIVER);

    /* features: MAC bit 5 */
    uint32_t hf = inl(iobase + 0);
    outl(iobase + 4, hf & (1u << 5));
    outb(iobase + 18, ST_ACK | ST_DRIVER | ST_FEATURES);

    /* Layout queues: desc@0 avail@256 used@4096 within each mem region */
    for (int i = 0; i < 8192; i++) { rx_mem[i] = 0; tx_mem[i] = 0; }
    rx_desc = (struct desc *)rx_mem;
    rx_avail = (struct avail *)(rx_mem + QSZ * 16);
    rx_used = (struct used *)(rx_mem + 4096);
    tx_desc = (struct desc *)tx_mem;
    tx_avail = (struct avail *)(tx_mem + QSZ * 16);
    tx_used = (struct used *)(tx_mem + 4096);
    rx_last_used = tx_last_used = 0;

    /* Queue 0 = RX */
    outw(iobase + 14, 0);
    uint16_t qsz = inw(iobase + 12);
    if (qsz < 4) return -1;
    outl(iobase + 8, (uint32_t)((uint64_t)(uintptr_t)rx_mem >> 12));

    /* Queue 1 = TX */
    outw(iobase + 14, 1);
    qsz = inw(iobase + 12);
    if (qsz < 4) return -1;
    outl(iobase + 8, (uint32_t)((uint64_t)(uintptr_t)tx_mem >> 12));

    /* Post RX buffers before DRIVER_OK */
    for (int i = 0; i < QSZ; i++) rx_post(i);
    outw(iobase + 16, 0); /* notify RX */

    outb(iobase + 18, ST_ACK | ST_DRIVER | ST_FEATURES | ST_OK);

    /* MAC from config (legacy config @ +20) */
    for (int i = 0; i < 6; i++)
        mac[i] = inb(iobase + 20 + i);

    ready = 1;
    tx_count = rx_count = 0;
    last_rx_len = 0;
    NW("virtio-net-pci: legacy IO @");
    NH(iobase);
    NW(" mac=");
    for (int i = 0; i < 6; i++) {
        NH(mac[i]);
        if (i < 5) NW(":");
    }
    NW("\n");
    return 0;
#endif
}

int virtio_net_pci_ready(void) { return ready; }

void virtio_net_pci_mac(uint8_t out[6]) {
    for (int i = 0; i < 6; i++) out[i] = mac[i];
}

int virtio_net_pci_send(const void *frame, uint32_t len) {
    if (!ready || !frame || len < 14 || len > 1514) return -1;
    for (int i = 0; i < 10; i++) ((uint8_t *)&tx_hdr)[i] = 0;
    for (uint32_t i = 0; i < len; i++)
        tx_frame[i] = ((const uint8_t *)frame)[i];

    tx_desc[0].addr = (uint64_t)(uintptr_t)&tx_hdr;
    tx_desc[0].len = 10;
    tx_desc[0].flags = DESC_NEXT;
    tx_desc[0].next = 1;
    tx_desc[1].addr = (uint64_t)(uintptr_t)tx_frame;
    tx_desc[1].len = len;
    tx_desc[1].flags = 0;
    tx_desc[1].next = 0;

    uint16_t a = tx_avail->idx;
    tx_avail->ring[a % QSZ] = 0;
    mb();
    tx_avail->idx = a + 1;
    mb();
    outw(iobase + 16, 1); /* notify TX */

    for (volatile int s = 0; s < 500000; s++) {
        mb();
        if (tx_used->idx != tx_last_used) {
            tx_last_used = tx_used->idx;
            break;
        }
    }
    tx_count++;
    return 0;
}

int virtio_net_pci_poll(void *out, uint32_t max) {
    if (!ready) return 0;
    mb();
    if (rx_used->idx == rx_last_used) {
        /* nudge RX queue and brief spin for host SLIRP */
        outw(iobase + 16, 0);
        for (volatile int s = 0; s < 5000; s++) mb();
        mb();
        if (rx_used->idx == rx_last_used) return 0;
    }
    uint16_t slot = rx_last_used % QSZ;
    uint32_t id = rx_used->ring[slot].id;
    uint32_t tot = rx_used->ring[slot].len;
    rx_last_used++;
    if (id >= QSZ) id %= QSZ;

    uint32_t payload = (tot > 10) ? (tot - 10) : 0;
    if (payload > max) payload = max;
    if (payload > RX_BUF_SIZE - 10) payload = RX_BUF_SIZE - 10;
    for (uint32_t i = 0; i < payload; i++)
        ((uint8_t *)out)[i] = rx_bufs[id][10 + i];
    last_rx_len = payload;
    for (uint32_t i = 0; i < payload; i++) last_rx[i] = rx_bufs[id][10 + i];
    rx_count++;
    rx_post((int)id);
    outw(iobase + 16, 0);
    return (int)payload;
}

int virtio_net_pci_drain(int max_pkts) {
    uint8_t tmp[RX_BUF_SIZE];
    int n = 0;
    for (int i = 0; i < max_pkts; i++) {
        if (virtio_net_pci_poll(tmp, sizeof(tmp)) <= 0) break;
        n++;
    }
    return n;
}

uint64_t virtio_net_pci_tx_count(void) { return tx_count; }
uint64_t virtio_net_pci_rx_count(void) { return rx_count; }
uint32_t virtio_net_pci_last_rx_len(void) { return last_rx_len; }
const uint8_t *virtio_net_pci_last_rx(void) { return last_rx; }
