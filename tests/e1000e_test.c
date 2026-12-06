/* Host test for kernel/e1000e.c (DRIVERS D12 slice A): fake PCI config
 * space for probe, fake register file for reset / MAC / link. */
#include <stdio.h>
#include <string.h>
#include "../kernel/include/e1000e.h"
#include "../kernel/include/pci.h"

static int fails;
#define CHECK(c, ...) do { if (!(c)) { fails++; printf("FAIL %s:%d ", __FILE__, __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)

/* --- fake PCI: one device at 00:03.0 --- */
static uint16_t f_dev_id = 0x10D3;
static uint32_t f_bar0 = 0xFEBC0000u, f_bar1 = 0;
static int bus_master;
uint32_t pci_cfg_read32(uint8_t b, uint8_t d, uint8_t f, uint8_t o) {
    if (b || d != 3 || f) return 0xFFFFFFFFu;
    if (o == 0x00) return (uint32_t)f_dev_id << 16 | 0x8086;
    if (o == 0x10) return f_bar0;
    if (o == 0x14) return f_bar1;
    return 0;
}
uint16_t pci_cfg_read16(uint8_t b, uint8_t d, uint8_t f, uint8_t o) { return (uint16_t)(pci_cfg_read32(b, d, f, o & 0xFC) >> ((o & 2) * 8)); }
uint8_t pci_cfg_read8(uint8_t b, uint8_t d, uint8_t f, uint8_t o) { return (uint8_t)(pci_cfg_read32(b, d, f, o & 0xFC) >> ((o & 3) * 8)); }
void pci_cfg_write32(uint8_t b, uint8_t d, uint8_t f, uint8_t o, uint32_t v) { (void)b; (void)d; (void)f; (void)o; (void)v; }
void pci_cfg_write16(uint8_t b, uint8_t d, uint8_t f, uint8_t o, uint16_t v) { (void)b; (void)d; (void)f; (void)o; (void)v; }
void pci_cfg_write8(uint8_t b, uint8_t d, uint8_t f, uint8_t o, uint8_t v) { (void)b; (void)d; (void)f; (void)o; (void)v; }
void pci_enable_bus_master(uint8_t b, uint8_t d, uint8_t f) { (void)b; (void)d; (void)f; bus_master = 1; }
uint64_t pci_bar_addr(uint8_t b, uint8_t d, uint8_t f, int bar) { (void)b; (void)d; (void)f; (void)bar; return 0; }

/* --- fake register file --- */
struct fake {
    uint32_t ctrl, status, ral, rah, imc_writes, icr_reads;
    uint16_t nvm[64];
    int rst_sticky;      /* CTRL.RST never clears */
    int eerd_dead;       /* EERD never reports DONE */
    int lu_after;        /* STATUS.LU appears after this many STATUS reads (-1 never) */
    int status_reads;
    uint32_t eerd;
};
static uint32_t f_rd(void *ctx, uint32_t reg) {
    struct fake *f = ctx;
    switch (reg) {
    case E1000E_CTRL: { uint32_t v = f->ctrl; if (!f->rst_sticky) f->ctrl &= ~E1000E_CTRL_RST; return v; }
    case E1000E_STATUS:
        f->status_reads++;
        if (f->lu_after >= 0 && f->status_reads > f->lu_after) return f->status | E1000E_STATUS_LU;
        return f->status & ~E1000E_STATUS_LU;
    case E1000E_EERD: return f->eerd;
    case E1000E_ICR: f->icr_reads++; return 0;
    case E1000E_RAL0: return f->ral;
    case E1000E_RAH0: return f->rah;
    }
    return 0;
}
static void f_wr(void *ctx, uint32_t reg, uint32_t v) {
    struct fake *f = ctx;
    switch (reg) {
    case E1000E_CTRL: f->ctrl = v; break;
    case E1000E_IMC: f->imc_writes++; break;
    case E1000E_RAL0: f->ral = v; break;
    case E1000E_RAH0: f->rah = v; break;
    case E1000E_EERD:
        if (v & E1000E_EERD_START && !f->eerd_dead) {
            unsigned w = (v >> E1000E_EERD_ADDR_SHIFT) & 63;
            f->eerd = (uint32_t)f->nvm[w] << E1000E_EERD_DATA_SHIFT | E1000E_EERD_DONE;
        } else {
            f->eerd = 0;
        }
        break;
    }
}
static void attach(struct e1000e_dev *d, struct fake *f) {
    memset(d, 0, sizeof *d);
    d->ops.rd = f_rd; d->ops.wr = f_wr; d->ops.delay = NULL; d->ops.ctx = f;
}

int main(void) {
    CHECK(e1000e_supported(0x8086, 0x10D3) && e1000e_supported(0x8086, 0x15BC), "known ids");
    CHECK(!e1000e_supported(0x8086, 0x100E) && !e1000e_supported(0x10EC, 0x10D3), "e1000 (82540) / non-Intel rejected");

    struct e1000e_dev d;
    memset(&d, 0, sizeof d);
    CHECK(e1000e_probe(&d) == 0 && d.bus == 0 && d.dev == 3 && d.fn == 0, "probe finds 00:03.0");
    CHECK(d.device_id == 0x10D3 && d.mmio_phys == 0xFEBC0000u && bus_master, "bar0 + bus master");
    f_bar0 = 0xFE000004u; f_bar1 = 0x1;           /* 64-bit BAR */
    CHECK(e1000e_probe(&d) == 0 && d.mmio_phys == 0x1FE000000ull, "64-bit bar %llx", (unsigned long long)d.mmio_phys);
    f_bar0 = 0xC001;                               /* IO BAR */
    CHECK(e1000e_probe(&d) == -1, "IO BAR rejected");
    f_bar0 = 0xFEBC0000u; f_dev_id = 0x100E;
    CHECK(e1000e_probe(&d) == -1, "no supported device");
    f_dev_id = 0x10D3;

    /* Reset. */
    struct fake f;
    memset(&f, 0, sizeof f); f.lu_after = -1;
    attach(&d, &f);
    CHECK(e1000e_reset(&d) == 0 && f.imc_writes == 2 && f.icr_reads == 1, "reset masks irqs + clears ICR");
    f.rst_sticky = 1;
    CHECK(e1000e_reset(&d) == -1, "stuck RST reported");
    f.rst_sticky = 0;

    /* MAC from RAL/RAH. */
    f.ral = 0x563412F0u; f.rah = E1000E_RAH_AV | 0xBC9A;
    CHECK(e1000e_read_mac(&d) == 0 && !d.mac_from_nvm, "mac from RAL");
    CHECK(d.mac[0] == 0xF0 && d.mac[1] == 0x12 && d.mac[3] == 0x56 && d.mac[4] == 0x9A && d.mac[5] == 0xBC, "mac bytes");
    /* MAC from NVM when AV clear; written back with AV. */
    f.ral = 0; f.rah = 0;
    f.nvm[0] = 0x1B00; f.nvm[1] = 0x3C21; f.nvm[2] = 0x5E4D;   /* 00:1b:21:3c:4d:5e */
    CHECK(e1000e_read_mac(&d) == 0 && d.mac_from_nvm, "mac from nvm");
    CHECK(d.mac[0] == 0x00 && d.mac[1] == 0x1B && d.mac[2] == 0x21 && d.mac[5] == 0x5E, "nvm bytes");
    CHECK(f.ral == 0x3C211B00u && f.rah == (E1000E_RAH_AV | 0x5E4D), "written back ral=%08x rah=%08x", f.ral, f.rah);
    /* Invalid MACs. */
    f.rah = 0; f.nvm[0] = f.nvm[1] = f.nvm[2] = 0xFFFF;
    CHECK(e1000e_read_mac(&d) == -1, "all-ones rejected");
    f.rah = 0; f.nvm[0] = 0x0001; f.nvm[1] = 0x2233; f.nvm[2] = 0x4455;
    CHECK(e1000e_read_mac(&d) == -1, "multicast rejected");
    f.rah = 0; f.eerd_dead = 1;
    CHECK(e1000e_read_mac(&d) == -1, "nvm timeout");
    f.eerd_dead = 0;

    /* Link. */
    f.ctrl = E1000E_CTRL_LRST | E1000E_CTRL_PHY_RST | E1000E_CTRL_ILOS;
    f.status = E1000E_STATUS_FD | (2u << E1000E_STATUS_SPEED_SHIFT);
    f.lu_after = 3; f.status_reads = 0;
    CHECK(e1000e_link_init(&d, 10) == 1 && d.link_up && d.speed_mbps == 1000 && d.full_duplex, "link up 1000 FD");
    CHECK((f.ctrl & E1000E_CTRL_SLU) && (f.ctrl & E1000E_CTRL_ASDE), "SLU+ASDE set");
    CHECK(!(f.ctrl & (E1000E_CTRL_LRST | E1000E_CTRL_PHY_RST | E1000E_CTRL_ILOS)), "LRST/PHY_RST/ILOS cleared");
    f.lu_after = -1; f.status_reads = 0;
    CHECK(e1000e_link_init(&d, 5) == 0 && !d.link_up && d.speed_mbps == 0, "no cable: down, not error");
    CHECK(f.status_reads == 6, "bounded polling %d", f.status_reads);

    /* Bring-up end to end. */
    memset(&f, 0, sizeof f);
    f.ral = 0x563412F0u; f.rah = E1000E_RAH_AV | 0xBC9A; f.lu_after = 0; f.status = 1u << E1000E_STATUS_SPEED_SHIFT;
    attach(&d, &f);
    CHECK(e1000e_bringup(&d) == 0 && d.link_up && d.speed_mbps == 100 && !d.full_duplex, "bringup");
    struct e1000e_dev none;
    memset(&none, 0, sizeof none);
    CHECK(e1000e_reset(&none) == -1 && e1000e_read_mac(&none) == -1, "no ops guarded");

    if (fails) { printf("e1000e: %d failure(s)\n", fails); return 1; }
    printf("e1000e: ok\n");
    return 0;
}
