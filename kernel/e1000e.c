#include "include/e1000e.h"

static const uint16_t SUPPORTED[] = {
    0x10D3u, /* 82574L */
    0x10F6u, /* 82574LA */
    0x156Fu, /* I219-LM */
    0x1570u, /* I219-V */
    0x15B7u, /* I219-LM (2) */
    0x15B8u, /* I219-V (2) */
    0x15B9u  /* I219-LM (3) */
};

int e1000e_pci_match(uint16_t vendor, uint16_t device) {
    unsigned i;
    if (vendor != E1000E_VENDOR) return 0;
    for (i = 0; i < sizeof SUPPORTED / sizeof SUPPORTED[0]; i++) {
        if (SUPPORTED[i] == device) return 1;
    }
    return 0;
}

int e1000e_bar_decode(uint32_t bar_lo, uint32_t bar_hi, uint64_t *base) {
    uint64_t addr;
    if ((bar_lo & 0x1u) != 0u) return E1000E_ERR_NOT_MEM_BAR; /* I/O space */
    addr = (uint64_t)(bar_lo & 0xFFFFFFF0u);
    if (((bar_lo >> 1) & 0x3u) == 0x2u) addr |= (uint64_t)bar_hi << 32; /* 64-bit BAR */
    if (addr == 0u) return E1000E_ERR_NOT_MEM_BAR;
    *base = addr;
    return E1000E_OK;
}

static int mac_valid(const uint8_t m[6]) {
    unsigned i;
    unsigned zeros = 0;
    unsigned ones = 0;
    for (i = 0; i < 6u; i++) {
        if (m[i] == 0x00u) zeros++;
        if (m[i] == 0xFFu) ones++;
    }
    if (zeros == 6u || ones == 6u) return 0;
    return (m[0] & 0x1u) == 0u; /* unicast only */
}

static int eeprom_word(const struct e1000e_regs_ops *ops, void *ctx,
                       unsigned addr, uint16_t *out) {
    unsigned i;
    uint32_t v;
    ops->write(ctx, E1000E_EERD, (addr << 2) | E1000E_EERD_START);
    for (i = 0; i < E1000E_SPINS; i++) {
        v = ops->read(ctx, E1000E_EERD);
        if ((v & E1000E_EERD_DONE) != 0u) {
            *out = (uint16_t)(v >> 16);
            return E1000E_OK;
        }
    }
    return E1000E_ERR_EEPROM_TIMEOUT;
}

int e1000e_read_mac(const struct e1000e_regs_ops *ops, void *ctx, uint8_t mac[6]) {
    uint32_t ral = ops->read(ctx, E1000E_RAL0);
    uint32_t rah = ops->read(ctx, E1000E_RAH0);
    unsigned w;
    mac[0] = (uint8_t)ral;
    mac[1] = (uint8_t)(ral >> 8);
    mac[2] = (uint8_t)(ral >> 16);
    mac[3] = (uint8_t)(ral >> 24);
    mac[4] = (uint8_t)rah;
    mac[5] = (uint8_t)(rah >> 8);
    if ((rah & E1000E_RAH_AV) != 0u && mac_valid(mac)) return E1000E_OK;

    for (w = 0; w < 3u; w++) {
        uint16_t word = 0;
        int rc = eeprom_word(ops, ctx, w, &word);
        if (rc != E1000E_OK) return rc;
        mac[w * 2u] = (uint8_t)word;
        mac[w * 2u + 1u] = (uint8_t)(word >> 8);
    }
    return mac_valid(mac) ? E1000E_OK : E1000E_ERR_NO_MAC;
}

int e1000e_reset(const struct e1000e_regs_ops *ops, void *ctx) {
    unsigned i;
    ops->write(ctx, E1000E_IMC, 0xFFFFFFFFu);
    ops->write(ctx, E1000E_CTRL, ops->read(ctx, E1000E_CTRL) | E1000E_CTRL_RST);
    for (i = 0; i < E1000E_SPINS; i++) {
        if ((ops->read(ctx, E1000E_CTRL) & E1000E_CTRL_RST) == 0u) {
            ops->write(ctx, E1000E_IMC, 0xFFFFFFFFu);
            (void)ops->read(ctx, E1000E_ICR); /* read clears pending causes */
            return E1000E_OK;
        }
    }
    return E1000E_ERR_RESET_TIMEOUT;
}

int e1000e_link_init(const struct e1000e_regs_ops *ops, void *ctx) {
    uint32_t ctrl = ops->read(ctx, E1000E_CTRL);
    ctrl |= E1000E_CTRL_SLU | E1000E_CTRL_ASDE;
    ctrl &= ~(E1000E_CTRL_LRST | E1000E_CTRL_PHY_RST | E1000E_CTRL_ILOS);
    ops->write(ctx, E1000E_CTRL, ctrl);
    if ((ops->read(ctx, E1000E_STATUS) & E1000E_STATUS_LU) == 0u) return E1000E_ERR_NO_LINK;
    return E1000E_OK;
}
