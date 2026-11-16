/*
 * Amazon ENA (Elastic Network Adapter) for EC2 Nitro.
 * One admin queue and one TX/RX pair, polled. Descriptor layout lives in
 * ena_desc.c so the host tests can run it without a device. QEMU has no
 * ENA model; this file's MMIO path runs only when the PCI function is present.
 */
#include "include/ena_desc.h"
#include "include/kernel.h"
#include "include/pci.h"

#define ENA_VENDOR 0x1d0fu
#define ENA_REG_AQ_BASE_LO 0x10u
#define ENA_REG_AQ_BASE_HI 0x14u
#define ENA_REG_AQ_CAPS    0x18u
#define ENA_REG_ACQ_BASE_LO 0x20u
#define ENA_REG_ACQ_BASE_HI 0x24u
#define ENA_REG_ACQ_CAPS   0x28u
#define ENA_REG_AQ_DB      0x2cu
#define ENA_REG_DEV_CTL    0x54u
#define ENA_REG_DEV_STS    0x58u
#define ENA_DEV_RESET      0x1u
#define ENA_STS_READY      0x1u
#define ENA_STS_RESET_DONE 0x10u
#define ENA_STS_FATAL      0x20u

#define PTE_P   (1ULL << 0)
#define PTE_W   (1ULL << 1)
#define PTE_PWT (1ULL << 3)
#define PTE_PCD (1ULL << 4)
#define PTE_PS  (1ULL << 7)

extern uint64_t pml4_boot[];

static uint8_t admin_sq[ENA_Q_DEPTH * ENA_AQ_ENTRY_SIZE] __attribute__((aligned(4096)));
static uint8_t admin_cq[ENA_Q_DEPTH * ENA_ACQ_ENTRY_SIZE] __attribute__((aligned(4096)));
static uint8_t tx_sq_mem[ENA_Q_DEPTH * ENA_TX_DESC_SIZE] __attribute__((aligned(4096)));
static uint8_t tx_cq_mem[ENA_Q_DEPTH * ENA_TX_CDESC_SIZE] __attribute__((aligned(4096)));
static uint8_t rx_sq_mem[ENA_Q_DEPTH * ENA_RX_DESC_SIZE] __attribute__((aligned(4096)));
static uint8_t rx_cq_mem[ENA_Q_DEPTH * ENA_RX_CDESC_SIZE] __attribute__((aligned(4096)));
static uint8_t tx_frame[2048] __attribute__((aligned(64)));
static uint8_t rx_frame[ENA_Q_DEPTH][2048] __attribute__((aligned(64)));
static uint64_t extra_pdpt[512] __attribute__((aligned(4096)));
static uint64_t extra_pd[512] __attribute__((aligned(4096)));
static int extra_pdpt_used;
static int extra_pd_used;

static volatile uint8_t *regs;
static struct ena_ring admin_q;
static struct ena_ring tx_q;
static struct ena_ring rx_q;
static uint32_t tx_db_off;
static uint32_t rx_db_off;
static uint32_t tx_cq_db_off;
static uint32_t rx_cq_db_off;
static uint8_t mac[6];
static int ready;
static uint64_t tx_count;
static uint64_t rx_count;

static void ew(const char *s) { console_write(s); }

static uint32_t r32(uint32_t off) {
    return *(volatile uint32_t *)(regs + off);
}

static void w32(uint32_t off, uint32_t v) {
    *(volatile uint32_t *)(regs + off) = v;
}

static void fence(void) {
    __asm__ volatile ("mfence" ::: "memory");
}

static int map_mmio(uint64_t phys) {
    if (!phys) return -1;
    uint64_t page = phys & ~((1ULL << 21) - 1);
    uint64_t pml4i = (page >> 39) & 0x1FFULL;
    uint64_t pdpti = (page >> 30) & 0x1FFULL;
    uint64_t pdi = (page >> 21) & 0x1FFULL;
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
    pd[pdi] = page | PTE_P | PTE_W | PTE_PS | PTE_PCD | PTE_PWT;
    uint64_t root;
    __asm__ volatile ("mov %%cr3, %0" : "=r"(root));
    __asm__ volatile ("mov %0, %%cr3" :: "r"(root) : "memory");
    return 0;
}

static int find_ena(uint8_t *bus, uint8_t *dev, uint8_t *fn) {
    for (uint16_t b = 0; b < 256; b++) {
        for (uint8_t d = 0; d < 32; d++) {
            for (uint8_t f = 0; f < 8; f++) {
                uint16_t ven = pci_cfg_read16((uint8_t)b, d, f, 0x00);
                if (ven == 0xffff) {
                    if (f == 0) break;
                    continue;
                }
                if (ven != ENA_VENDOR) continue;
                uint32_t classc = pci_cfg_read32((uint8_t)b, d, f, 0x08);
                if (((classc >> 24) & 0xff) != 0x02) continue;
                *bus = (uint8_t)b;
                *dev = d;
                *fn = f;
                return 0;
            }
        }
    }
    return -1;
}

static uint64_t bar0(uint8_t bus, uint8_t dev, uint8_t fn) {
    uint32_t lo = pci_cfg_read32(bus, dev, fn, 0x10);
    if (lo & 1u) return 0;
    uint64_t addr = (uint64_t)(lo & 0xFFFFFFF0u);
    if (((lo >> 1) & 3u) == 2u) {
        uint32_t hi = pci_cfg_read32(bus, dev, fn, 0x14);
        addr |= (uint64_t)hi << 32;
    }
    return addr;
}

static int wait_sts(uint32_t mask, int want_set) {
    uint64_t start = timer_ticks();
    for (uint32_t i = 0; i < 20000000u; i++) {
        uint32_t st = r32(ENA_REG_DEV_STS);
        if (st & ENA_STS_FATAL) return -1;
        int on = (st & mask) != 0;
        if (on == want_set) return 0;
        if (timer_ticks() - start > 300) return -1;
    }
    return -1;
}

static int admin_post(uint8_t filled[ENA_AQ_ENTRY_SIZE]) {
    if (!ena_ring_space(&admin_q)) return -1;
    uint16_t idx = (uint16_t)(admin_q.tail & (admin_q.depth - 1));
    uint8_t *slot = admin_sq + idx * ENA_AQ_ENTRY_SIZE;
    for (int i = 0; i < ENA_AQ_ENTRY_SIZE; i++) slot[i] = filled[i];
    uint16_t db = ena_ring_doorbell(&admin_q, slot, ENA_DESC_PHASE_BIT);
    fence();
    w32(ENA_REG_AQ_DB, db);
    uint64_t start = timer_ticks();
    for (uint32_t i = 0; i < 20000000u; i++) {
        if (ena_ring_cq_ready(&admin_q, ENA_DESC_PHASE_BIT)) {
            uint16_t cidx = (uint16_t)(admin_q.head & (admin_q.depth - 1));
            uint8_t *cqe = admin_cq + cidx * ENA_ACQ_ENTRY_SIZE;
            uint8_t status = ena_acq_status(cqe);
            for (int b = 0; b < ENA_ACQ_ENTRY_SIZE; b++) filled[b] = cqe[b];
            ena_ring_cq_advance(&admin_q);
            return status == 0 ? 0 : -1;
        }
        if (timer_ticks() - start > 300) return -1;
    }
    return -1;
}

static int post_rx(uint16_t req) {
    if (!ena_ring_space(&rx_q)) return -1;
    uint16_t idx = (uint16_t)(rx_q.tail & (rx_q.depth - 1));
    uint8_t *slot = rx_sq_mem + idx * ENA_RX_DESC_SIZE;
    ena_rx_desc(slot, req, rx_q.sq_phase,
                (uint64_t)(uintptr_t)rx_frame[req], 2048);
    uint16_t db = ena_ring_doorbell(&rx_q, slot, ENA_DESC_PHASE_BIT);
    fence();
    w32(rx_db_off, db);
    return 0;
}

int ena_init(void) {
    ready = 0;
#if !(defined(__x86_64__) || defined(__amd64__))
    return -1;
#else
    uint8_t bus, dev, fn;
    if (find_ena(&bus, &dev, &fn) < 0) return -1;
    uint64_t bar = bar0(bus, dev, fn);
    if (!bar || map_mmio(bar) < 0) {
        ew("ena: BAR map failed\n");
        return -1;
    }
    regs = (volatile uint8_t *)(uintptr_t)bar;
    pci_enable_bus_master(bus, dev, fn);

    w32(ENA_REG_DEV_CTL, ENA_DEV_RESET | (9u << 28)); /* OS trigger */
    if (wait_sts(ENA_STS_RESET_DONE, 1) < 0 || wait_sts(ENA_STS_READY, 1) < 0) {
        ew("ena: reset timeout\n");
        return -1;
    }

    ena_ring_init(&admin_q, admin_sq, admin_cq, ENA_Q_DEPTH,
                  ENA_AQ_ENTRY_SIZE, ENA_ACQ_ENTRY_SIZE);
    uint32_t caps = ENA_Q_DEPTH | (ENA_AQ_ENTRY_SIZE << 16);
    w32(ENA_REG_AQ_BASE_LO, (uint32_t)(uint64_t)(uintptr_t)admin_sq);
    w32(ENA_REG_AQ_BASE_HI, (uint32_t)(((uint64_t)(uintptr_t)admin_sq) >> 32));
    w32(ENA_REG_AQ_CAPS, caps);
    w32(ENA_REG_ACQ_BASE_LO, (uint32_t)(uint64_t)(uintptr_t)admin_cq);
    w32(ENA_REG_ACQ_BASE_HI, (uint32_t)(((uint64_t)(uintptr_t)admin_cq) >> 32));
    w32(ENA_REG_ACQ_CAPS, ENA_Q_DEPTH | (ENA_ACQ_ENTRY_SIZE << 16));
    fence();
    w32(ENA_REG_AQ_DB, 0);

    uint8_t cmd[ENA_AQ_ENTRY_SIZE];
    uint16_t id = admin_q.next_id++;
    ena_aq_get_feature(cmd, id, admin_q.sq_phase, ENA_FEAT_DEVICE_ATTRIBUTES);
    if (admin_post(cmd) < 0) {
        ew("ena: device attributes failed\n");
        return -1;
    }
    ena_attr_read_mac(cmd, mac);

    ena_ring_init(&rx_q, rx_sq_mem, rx_cq_mem, ENA_Q_DEPTH,
                  ENA_RX_DESC_SIZE, ENA_RX_CDESC_SIZE);
    ena_ring_init(&tx_q, tx_sq_mem, tx_cq_mem, ENA_Q_DEPTH,
                  ENA_TX_DESC_SIZE, ENA_TX_CDESC_SIZE);

    id = admin_q.next_id++;
    ena_aq_create_cq(cmd, id, admin_q.sq_phase, ENA_Q_DEPTH,
                     (uint64_t)(uintptr_t)rx_cq_mem);
    if (admin_post(cmd) < 0) {
        ew("ena: create rx cq failed\n");
        return -1;
    }
    rx_cq_db_off = (uint32_t)cmd[16] | ((uint32_t)cmd[17] << 8) |
                   ((uint32_t)cmd[18] << 16) | ((uint32_t)cmd[19] << 24);
    uint16_t rx_cq_idx = (uint16_t)(cmd[8] | (cmd[9] << 8));

    id = admin_q.next_id++;
    ena_aq_create_sq(cmd, id, admin_q.sq_phase, ENA_SQ_DIR_RX, rx_cq_idx, ENA_Q_DEPTH,
                     (uint64_t)(uintptr_t)rx_sq_mem);
    if (admin_post(cmd) < 0) {
        ew("ena: create rx sq failed\n");
        return -1;
    }
    rx_db_off = (uint32_t)cmd[12] | ((uint32_t)cmd[13] << 8) |
                ((uint32_t)cmd[14] << 16) | ((uint32_t)cmd[15] << 24);

    id = admin_q.next_id++;
    ena_aq_create_cq(cmd, id, admin_q.sq_phase, ENA_Q_DEPTH,
                     (uint64_t)(uintptr_t)tx_cq_mem);
    if (admin_post(cmd) < 0) {
        ew("ena: create tx cq failed\n");
        return -1;
    }
    tx_cq_db_off = (uint32_t)cmd[16] | ((uint32_t)cmd[17] << 8) |
                   ((uint32_t)cmd[18] << 16) | ((uint32_t)cmd[19] << 24);
    uint16_t tx_cq_idx = (uint16_t)(cmd[8] | (cmd[9] << 8));

    id = admin_q.next_id++;
    ena_aq_create_sq(cmd, id, admin_q.sq_phase, ENA_SQ_DIR_TX, tx_cq_idx, ENA_Q_DEPTH,
                     (uint64_t)(uintptr_t)tx_sq_mem);
    if (admin_post(cmd) < 0) {
        ew("ena: create tx sq failed\n");
        return -1;
    }
    tx_db_off = (uint32_t)cmd[12] | ((uint32_t)cmd[13] << 8) |
                ((uint32_t)cmd[14] << 16) | ((uint32_t)cmd[15] << 24);

    for (uint16_t i = 0; i < ENA_Q_DEPTH - 1; i++) {
        if (post_rx(i) < 0) {
            ew("ena: post rx failed\n");
            return -1;
        }
    }

    ready = 1;
    tx_count = rx_count = 0;
    ew("ena: mac=");
    for (int i = 0; i < 6; i++) {
        console_write_hex(mac[i]);
        if (i < 5) ew(":");
    }
    ew("\n");
    return 0;
#endif
}

int ena_ready(void) { return ready; }

void ena_mac(uint8_t out[6]) {
    for (int i = 0; i < 6; i++) out[i] = mac[i];
}

int ena_send(const void *frame, uint32_t len) {
    if (!ready || !frame || len < 14 || len > 1514) return -1;
    if (!ena_ring_space(&tx_q)) return -1;
    for (uint32_t i = 0; i < len; i++)
        tx_frame[i] = ((const uint8_t *)frame)[i];
    uint16_t idx = (uint16_t)(tx_q.tail & (tx_q.depth - 1));
    uint8_t *slot = tx_sq_mem + idx * ENA_TX_DESC_SIZE;
    uint16_t req = tx_q.next_id++;
    ena_tx_desc(slot, req, tx_q.sq_phase, (uint64_t)(uintptr_t)tx_frame, (uint16_t)len);
    uint16_t db = ena_ring_doorbell(&tx_q, slot, ENA_DESC_PHASE_BIT);
    fence();
    w32(tx_db_off, db);

    uint64_t start = timer_ticks();
    for (uint32_t i = 0; i < 20000000u; i++) {
        uint16_t cidx = (uint16_t)(tx_q.head & (tx_q.depth - 1));
        uint8_t *cdesc = tx_cq_mem + cidx * ENA_TX_CDESC_SIZE;
        if (ena_tx_cdesc_phase(cdesc) == tx_q.cq_phase) {
            ena_ring_cq_advance(&tx_q);
            if (tx_cq_db_off) w32(tx_cq_db_off, tx_q.head & (tx_q.depth - 1));
            tx_count++;
            return 0;
        }
        if (timer_ticks() - start > 300) return -1;
    }
    return -1;
}

int ena_poll(void *out, uint32_t max) {
    if (!ready || !out) return 0;
    uint16_t cidx = (uint16_t)(rx_q.head & (rx_q.depth - 1));
    uint8_t *cdesc = rx_cq_mem + cidx * ENA_RX_CDESC_SIZE;
    if (ena_rx_cdesc_phase(cdesc) != rx_q.cq_phase) return 0;
    uint16_t req = ena_rx_cdesc_req_id(cdesc);
    uint16_t len = ena_rx_cdesc_length(cdesc);
    if (req >= ENA_Q_DEPTH) req = (uint16_t)(req % ENA_Q_DEPTH);
    if (len > max) len = (uint16_t)max;
    if (len > 2048) len = 2048;
    for (uint16_t i = 0; i < len; i++)
        ((uint8_t *)out)[i] = rx_frame[req][i];
    ena_ring_cq_advance(&rx_q);
    if (rx_cq_db_off) w32(rx_cq_db_off, rx_q.head & (rx_q.depth - 1));
    post_rx(req);
    rx_count++;
    return (int)len;
}

int ena_drain(int max_pkts) {
    uint8_t tmp[1600];
    int n = 0;
    for (int i = 0; i < max_pkts; i++) {
        if (ena_poll(tmp, sizeof(tmp)) <= 0) break;
        n++;
    }
    return n;
}

uint64_t ena_tx_count(void) { return tx_count; }
uint64_t ena_rx_count(void) { return rx_count; }
