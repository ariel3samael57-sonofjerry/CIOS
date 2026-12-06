/*
 * DRIVERS D12 slice A: Intel e1000e PCI probe, BAR0 map, MAC read, reset
 * and link init. See kernel/include/e1000e.h.
 */
#include "include/e1000e.h"
#include "include/pci.h"

static const uint16_t e1000e_ids[] = {
    0x10D3,                                     /* 82574L */
    0x10F6,                                     /* 82574LA */
    0x153A, 0x153B,                             /* I217-LM / I217-V */
    0x155A, 0x1559, 0x15A0, 0x15A1, 0x15A2, 0x15A3, /* I218 */
    0x156F, 0x1570, 0x15B7, 0x15B8, 0x15B9,     /* I219 (SPT) */
    0x15D6, 0x15D7, 0x15D8, 0x15E3,             /* I219 (KBL) */
    0x15BB, 0x15BC, 0x15BD, 0x15BE,             /* I219 (CNP) */
    0x0D4C, 0x0D4D, 0x0D4E, 0x0D4F,             /* I219 (CMP) */
    0x15FB, 0x15FC, 0x1A1E, 0x1A1F,             /* I219 (TGP/ADP) */
};

int e1000e_supported(uint16_t vendor, uint16_t device) {
    if (vendor != E1000E_VENDOR_INTEL) return 0;
    for (unsigned i = 0; i < sizeof e1000e_ids / sizeof e1000e_ids[0]; i++)
        if (e1000e_ids[i] == device) return 1;
    return 0;
}

int e1000e_probe(struct e1000e_dev *d) {
    if (!d) return -1;
    for (unsigned b = 0; b < 256; b++) {
        for (uint8_t dv = 0; dv < 32; dv++) {
            for (uint8_t f = 0; f < 8; f++) {
                uint16_t ven = pci_cfg_read16((uint8_t)b, dv, f, 0x00);
                if (ven == 0xFFFF) {
                    if (f == 0) break;
                    continue;
                }
                uint16_t did = pci_cfg_read16((uint8_t)b, dv, f, 0x02);
                if (!e1000e_supported(ven, did)) {
                    if (f == 0 && !(pci_cfg_read8((uint8_t)b, dv, 0, 0x0E) & 0x80)) break;
                    continue;
                }
                uint32_t bar0 = pci_cfg_read32((uint8_t)b, dv, f, 0x10);
                if (bar0 & 1) return -1;                  /* must be a memory BAR */
                uint64_t phys = bar0 & 0xFFFFFFF0u;
                if (((bar0 >> 1) & 3) == 2)              /* 64-bit BAR: high half in BAR1 */
                    phys |= (uint64_t)pci_cfg_read32((uint8_t)b, dv, f, 0x14) << 32;
                if (!phys) return -1;
                d->bus = (uint8_t)b; d->dev = dv; d->fn = f;
                d->device_id = did;
                d->mmio_phys = phys;
                pci_enable_bus_master((uint8_t)b, dv, f);
                return 0;
            }
        }
    }
    return -1;
}

static uint32_t rd(struct e1000e_dev *d, uint32_t reg) { return d->ops.rd(d->ops.ctx, reg); }
static void wr(struct e1000e_dev *d, uint32_t reg, uint32_t v) { d->ops.wr(d->ops.ctx, reg, v); }
static void pause_us(struct e1000e_dev *d, unsigned us) { if (d->ops.delay) d->ops.delay(d->ops.ctx, us); }
static int ops_ok(const struct e1000e_dev *d) { return d && d->ops.rd && d->ops.wr; }

int e1000e_nvm_read(struct e1000e_dev *d, uint16_t word, uint16_t *out) {
    if (!ops_ok(d) || !out) return -1;
    wr(d, E1000E_EERD, ((uint32_t)word << E1000E_EERD_ADDR_SHIFT) | E1000E_EERD_START);
    for (unsigned i = 0; i < 10000; i++) {
        uint32_t v = rd(d, E1000E_EERD);
        if (v & E1000E_EERD_DONE) {
            *out = (uint16_t)(v >> E1000E_EERD_DATA_SHIFT);
            return 0;
        }
        pause_us(d, 5);
    }
    return -1;
}

static int mac_valid(const uint8_t m[6]) {
    int zero = 1, ones = 1;
    for (int i = 0; i < 6; i++) {
        if (m[i]) zero = 0;
        if (m[i] != 0xFF) ones = 0;
    }
    return !zero && !ones && !(m[0] & 1);   /* reject multicast bit */
}

int e1000e_read_mac(struct e1000e_dev *d) {
    if (!ops_ok(d)) return -1;
    uint32_t ral = rd(d, E1000E_RAL0), rah = rd(d, E1000E_RAH0);
    uint8_t m[6];
    d->mac_from_nvm = 0;
    if (rah & E1000E_RAH_AV) {
        for (int i = 0; i < 4; i++) m[i] = (uint8_t)(ral >> (8 * i));
        m[4] = (uint8_t)rah;
        m[5] = (uint8_t)(rah >> 8);
    } else {
        for (uint16_t w = 0; w < 3; w++) {
            uint16_t v;
            if (e1000e_nvm_read(d, w, &v)) return -1;
            m[2 * w] = (uint8_t)v;
            m[2 * w + 1] = (uint8_t)(v >> 8);
        }
        d->mac_from_nvm = 1;
    }
    if (!mac_valid(m)) return -1;
    for (int i = 0; i < 6; i++) d->mac[i] = m[i];
    wr(d, E1000E_RAL0, (uint32_t)m[0] | (uint32_t)m[1] << 8 | (uint32_t)m[2] << 16 | (uint32_t)m[3] << 24);
    wr(d, E1000E_RAH0, (uint32_t)m[4] | (uint32_t)m[5] << 8 | E1000E_RAH_AV);
    return 0;
}

int e1000e_reset(struct e1000e_dev *d) {
    if (!ops_ok(d)) return -1;
    wr(d, E1000E_IMC, 0xFFFFFFFFu);
    wr(d, E1000E_CTRL, rd(d, E1000E_CTRL) | E1000E_CTRL_RST);
    pause_us(d, 1000);
    unsigned i = 0;
    while ((rd(d, E1000E_CTRL) & E1000E_CTRL_RST) && i < 10000) { pause_us(d, 10); i++; }
    if (rd(d, E1000E_CTRL) & E1000E_CTRL_RST) return -1;
    wr(d, E1000E_IMC, 0xFFFFFFFFu);   /* reset re-enables nothing, but be explicit */
    (void)rd(d, E1000E_ICR);          /* read-to-clear pending causes */
    return 0;
}

int e1000e_link_init(struct e1000e_dev *d, unsigned polls) {
    if (!ops_ok(d)) return 0;
    uint32_t c = rd(d, E1000E_CTRL);
    c |= E1000E_CTRL_SLU | E1000E_CTRL_ASDE;
    c &= ~(E1000E_CTRL_LRST | E1000E_CTRL_PHY_RST | E1000E_CTRL_ILOS);
    wr(d, E1000E_CTRL, c);
    d->link_up = 0; d->speed_mbps = 0; d->full_duplex = 0;
    for (unsigned i = 0; i <= polls; i++) {
        uint32_t s = rd(d, E1000E_STATUS);
        if (s & E1000E_STATUS_LU) {
            static const unsigned speeds[4] = {10, 100, 1000, 1000};
            d->link_up = 1;
            d->speed_mbps = speeds[(s >> E1000E_STATUS_SPEED_SHIFT) & 3];
            d->full_duplex = (s & E1000E_STATUS_FD) ? 1 : 0;
            return 1;
        }
        pause_us(d, 1000);
    }
    return 0;
}

int e1000e_bringup(struct e1000e_dev *d) {
    if (e1000e_reset(d)) return -1;
    if (e1000e_read_mac(d)) return -1;
    e1000e_link_init(d, 2000);
    return 0;
}

static uint32_t mmio_rd(void *ctx, uint32_t reg) {
    return *(volatile uint32_t *)((uintptr_t)ctx + reg);
}
static void mmio_wr(void *ctx, uint32_t reg, uint32_t val) {
    *(volatile uint32_t *)((uintptr_t)ctx + reg) = val;
}
static void spin_delay(void *ctx, unsigned us) {
    (void)ctx;
    for (volatile unsigned i = 0; i < us * 100u; i++) { }
}

void e1000e_use_mmio(struct e1000e_dev *d) {
    if (!d) return;
    d->ops.rd = mmio_rd;
    d->ops.wr = mmio_wr;
    d->ops.delay = spin_delay;
    d->ops.ctx = (void *)(uintptr_t)d->mmio_phys;
}
