/* Host test for kernel/msi.c (DRIVERS D4 slice A) against a fake PCI
 * config space. Links kernel/msi.c only; pci_cfg_* are provided here. */
#include <stdio.h>
#include <string.h>
#include "../kernel/include/msi.h"
#include "../kernel/include/pci.h"

static uint8_t cfg[256];
static int fails;
#define CHECK(c, ...) do { if (!(c)) { fails++; printf("FAIL %s:%d ", __FILE__, __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)

uint32_t pci_cfg_read32(uint8_t b, uint8_t d, uint8_t f, uint8_t o) {
    (void)b; (void)d; (void)f; o &= 0xFC;
    return (uint32_t)cfg[o] | (uint32_t)cfg[o + 1] << 8 | (uint32_t)cfg[o + 2] << 16 | (uint32_t)cfg[o + 3] << 24;
}
uint16_t pci_cfg_read16(uint8_t b, uint8_t d, uint8_t f, uint8_t o) { (void)b; (void)d; (void)f; return (uint16_t)(cfg[o] | cfg[o + 1] << 8); }
uint8_t pci_cfg_read8(uint8_t b, uint8_t d, uint8_t f, uint8_t o) { (void)b; (void)d; (void)f; return cfg[o]; }
void pci_cfg_write32(uint8_t b, uint8_t d, uint8_t f, uint8_t o, uint32_t v) { (void)b; (void)d; (void)f; o &= 0xFC; for (int i = 0; i < 4; i++) cfg[o + i] = (uint8_t)(v >> (8 * i)); }
void pci_cfg_write16(uint8_t b, uint8_t d, uint8_t f, uint8_t o, uint16_t v) { (void)b; (void)d; (void)f; cfg[o] = (uint8_t)v; cfg[o + 1] = (uint8_t)(v >> 8); }
void pci_cfg_write8(uint8_t b, uint8_t d, uint8_t f, uint8_t o, uint8_t v) { (void)b; (void)d; (void)f; cfg[o] = v; }

static uint32_t rd32(int o) { return pci_cfg_read32(0, 0, 0, (uint8_t)o); }
static uint16_t rd16(int o) { return pci_cfg_read16(0, 0, 0, (uint8_t)o); }

/* Device: caps list 0x50 (PM, id 1) -> 0x60 (MSI, 64-bit, 8 msgs) -> 0x70 (MSI-X, 16 entries, BAR2 +0x2000). */
static void make_dev(void) {
    memset(cfg, 0, sizeof cfg);
    cfg[0x06] = 0x10;           /* status: capabilities list */
    cfg[0x34] = 0x50;
    cfg[0x50] = 0x01; cfg[0x51] = 0x60;
    cfg[0x60] = PCI_CAP_ID_MSI; cfg[0x61] = 0x70;
    cfg[0x62] = 0x80 | (3 << 1);          /* 64-bit, MMC = 8 messages */
    cfg[0x70] = PCI_CAP_ID_MSIX; cfg[0x71] = 0x00;
    cfg[0x72] = 15; cfg[0x73] = 0x40;     /* size-1 = 15, function mask set */
    cfg[0x74] = 0x02; cfg[0x75] = 0x20;   /* BIR 2, offset 0x2000 */
}

int main(void) {
    /* Allocator. */
    msi_vec_reset();
    CHECK(msi_vec_free_count() == MSI_VEC_COUNT, "all free");
    int a = msi_vec_alloc(1), b = msi_vec_alloc(8), c = msi_vec_alloc(1);
    CHECK(a == 0x40, "first single %#x", a);
    CHECK(b == 0x48 && (b & 7) == 0, "8-block aligned %#x", b);
    CHECK(c == 0x41, "single fills the gap %#x", c);
    CHECK(msi_vec_free_count() == MSI_VEC_COUNT - 10, "count after allocs");
    CHECK(msi_vec_alloc(3) == -1 && msi_vec_alloc(64) == -1 && msi_vec_alloc(0) == -1, "bad counts");
    CHECK(msi_vec_free((unsigned)b, 8) == 0, "free block");
    CHECK(msi_vec_free((unsigned)b, 8) == -1, "double free refused");
    CHECK(msi_vec_free(0x30, 1) == -1 && msi_vec_free(0xEF, 2) == -1, "out of range");
    msi_vec_reset();
    int got = 0;
    while (msi_vec_alloc(1) >= 0) got++;
    CHECK(got == (int)MSI_VEC_COUNT, "exhaust %d", got);
    CHECK(msi_vec_free_count() == 0, "none left");

    /* Message format. */
    CHECK(msi_compose_addr(0) == 0xFEE00000u && msi_compose_addr(3) == 0xFEE03000u, "addr");
    CHECK(msi_compose_data(0x48) == 0x48, "data");

    /* Capability walk. */
    make_dev();
    CHECK(pci_find_cap(0, 0, 0, PCI_CAP_ID_MSI) == 0x60, "msi cap");
    CHECK(pci_find_cap(0, 0, 0, PCI_CAP_ID_MSIX) == 0x70, "msix cap");
    CHECK(pci_find_cap(0, 0, 0, 0x09) == 0, "absent cap");
    cfg[0x61] = 0x50;   /* loop back to PM: guard must terminate */
    CHECK(pci_find_cap(0, 0, 0, 0x09) == 0, "cap loop terminates");
    make_dev();
    cfg[0x06] = 0;
    CHECK(pci_find_cap(0, 0, 0, PCI_CAP_ID_MSI) == 0, "no caps bit");

    /* MSI programming (64-bit layout: addr lo 0x64, hi 0x68, data 0x6C). */
    make_dev();
    CHECK(msi_enable(0, 0, 0, 0x48, 4, 2) == 0, "msi enable");
    CHECK(rd32(0x64) == 0xFEE02000u && rd32(0x68) == 0 && rd16(0x6C) == 0x48, "msi regs");
    CHECK((rd16(0x62) & 1) && ((rd16(0x62) >> 4) & 7) == 2, "enable + MME=log2(4)");
    CHECK(rd16(0x04) & 0x0400, "INTx disabled");
    CHECK(msi_enable(0, 0, 0, 0x48, 16, 0) == -2, "more than MMC");
    CHECK(msi_enable(0, 0, 0, 0x44, 8, 0) == -2, "misaligned base");
    msi_disable(0, 0, 0);
    CHECK(!(rd16(0x62) & 1), "msi disabled");
    /* 32-bit layout: data at cap+8. */
    make_dev();
    cfg[0x62] = 0;
    CHECK(msi_enable(0, 0, 0, 0x50, 1, 1) == 0 && rd16(0x68) == 0x50, "32-bit data offset");

    /* MSI-X. */
    make_dev();
    CHECK(msix_table_size(0, 0, 0) == 16, "msix size");
    int bir; uint32_t off;
    CHECK(msix_table_location(0, 0, 0, &bir, &off) == 0 && bir == 2 && off == 0x2000, "table loc");
    uint32_t table[16 * 4];
    for (int i = 0; i < 16; i++) table[i * 4 + 3] = 1;   /* reset state: masked */
    CHECK(msix_set_entry(table, 16, 5, 0x60, 1) == 0, "set entry");
    CHECK(table[20] == 0xFEE01000u && table[21] == 0 && table[22] == 0x60 && (table[23] & 1) == 0, "entry 5");
    CHECK((table[3] & 1) == 1, "other entries stay masked");
    CHECK(msix_set_entry(table, 16, 16, 0x60, 0) == -1, "idx bound");
    CHECK(msix_mask_entry(table, 16, 5, 1) == 0 && (table[23] & 1), "mask");
    CHECK(msix_enable(0, 0, 0) == 0 && (rd16(0x72) & 0x8000) && !(rd16(0x72) & 0x4000), "msix enabled, fmask clear");
    cfg[0x61] = 0;   /* drop MSI-X from the list */
    CHECK(msix_table_size(0, 0, 0) == 0 && msix_enable(0, 0, 0) == -1, "absent msix");

    if (fails) { printf("msi: %d failure(s)\n", fails); return 1; }
    printf("msi: ok\n");
    return 0;
}
