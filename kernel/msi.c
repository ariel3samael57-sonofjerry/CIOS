/*
 * DRIVERS D4 slice A: MSI / MSI-X vector allocator and programming.
 * See kernel/include/msi.h. Message format per Intel SDM vol. 3 10.11:
 * address 0xFEEx_xxxx with the destination APIC id in bits 19:12, data with
 * the vector in bits 7:0, delivery mode fixed (000) and edge trigger.
 */
#include "include/msi.h"
#include "include/pci.h"

#define PCI_STATUS        0x06
#define PCI_STATUS_CAPS   0x10
#define PCI_CAP_PTR       0x34
#define PCI_COMMAND       0x04
#define PCI_CMD_INTX_DIS  0x0400

#define MSI_CTRL_ENABLE   0x0001
#define MSI_CTRL_MMC_SHIFT 1      /* multiple message capable, bits 3:1 */
#define MSI_CTRL_MME_SHIFT 4      /* multiple message enable, bits 6:4 */
#define MSI_CTRL_64BIT    0x0080

#define MSIX_CTRL_ENABLE  0x8000
#define MSIX_CTRL_FMASK   0x4000
#define MSIX_CTRL_SIZE    0x07FF

static uint32_t vec_map[(MSI_VEC_COUNT + 31) / 32];

static int vec_used(unsigned i) { return (vec_map[i / 32] >> (i % 32)) & 1u; }
static void vec_set(unsigned i, int on) {
    if (on) vec_map[i / 32] |= 1u << (i % 32);
    else vec_map[i / 32] &= ~(1u << (i % 32));
}

void msi_vec_reset(void) {
    for (unsigned i = 0; i < sizeof vec_map / sizeof vec_map[0]; i++) vec_map[i] = 0;
}

static int pow2(unsigned x) { return x && !(x & (x - 1)); }

int msi_vec_alloc(unsigned count) {
    if (!pow2(count) || count > 32) return -1;
    /* Align the absolute vector number so MSI multi-message works (the
     * device ORs the message number into the low data bits). */
    unsigned start = (MSI_VEC_FIRST + count - 1) & ~(count - 1);
    for (unsigned v = start; v + count - 1 <= MSI_VEC_LAST; v += count) {
        unsigned base = v - MSI_VEC_FIRST, k = 0;
        while (k < count && !vec_used(base + k)) k++;
        if (k == count) {
            for (k = 0; k < count; k++) vec_set(base + k, 1);
            return (int)v;
        }
    }
    return -1;
}

int msi_vec_free(unsigned first, unsigned count) {
    if (!count || first < MSI_VEC_FIRST || first + count - 1 > MSI_VEC_LAST) return -1;
    for (unsigned k = 0; k < count; k++)
        if (!vec_used(first - MSI_VEC_FIRST + k)) return -1;
    for (unsigned k = 0; k < count; k++) vec_set(first - MSI_VEC_FIRST + k, 0);
    return 0;
}

unsigned msi_vec_free_count(void) {
    unsigned n = 0;
    for (unsigned i = 0; i < MSI_VEC_COUNT; i++) n += !vec_used(i);
    return n;
}

uint32_t msi_compose_addr(uint8_t dest_apic_id) {
    return MSI_ADDR_BASE | ((uint32_t)dest_apic_id << 12);
}

uint32_t msi_compose_data(uint8_t vector) {
    return (uint32_t)vector;   /* delivery mode 000 (fixed), level 0, edge */
}

uint8_t pci_find_cap(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t id) {
    if (!(pci_cfg_read16(bus, dev, fn, PCI_STATUS) & PCI_STATUS_CAPS)) return 0;
    uint8_t p = pci_cfg_read8(bus, dev, fn, PCI_CAP_PTR) & 0xFC;
    for (int guard = 0; p >= 0x40 && guard < 48; guard++) {
        if (pci_cfg_read8(bus, dev, fn, p) == id) return p;
        p = pci_cfg_read8(bus, dev, fn, (uint8_t)(p + 1)) & 0xFC;
    }
    return 0;
}

static void intx_disable(uint8_t bus, uint8_t dev, uint8_t fn) {
    uint16_t cmd = pci_cfg_read16(bus, dev, fn, PCI_COMMAND);
    pci_cfg_write16(bus, dev, fn, PCI_COMMAND, (uint16_t)(cmd | PCI_CMD_INTX_DIS));
}

int msi_enable(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t vector, unsigned count, uint8_t apic_id) {
    uint8_t cap = pci_find_cap(bus, dev, fn, PCI_CAP_ID_MSI);
    if (!cap) return -1;
    if (!pow2(count) || count > 32 || (vector & (count - 1))) return -2;
    uint16_t ctrl = pci_cfg_read16(bus, dev, fn, (uint8_t)(cap + 2));
    unsigned mmc = 1u << ((ctrl >> MSI_CTRL_MMC_SHIFT) & 7);
    if (count > mmc) return -2;
    unsigned log2c = 0;
    while ((1u << log2c) < count) log2c++;
    /* Disable while reprogramming. */
    ctrl &= (uint16_t)~MSI_CTRL_ENABLE;
    pci_cfg_write16(bus, dev, fn, (uint8_t)(cap + 2), ctrl);
    pci_cfg_write32(bus, dev, fn, (uint8_t)(cap + 4), msi_compose_addr(apic_id));
    uint8_t data_off;
    if (ctrl & MSI_CTRL_64BIT) {
        pci_cfg_write32(bus, dev, fn, (uint8_t)(cap + 8), 0);
        data_off = (uint8_t)(cap + 12);
    } else {
        data_off = (uint8_t)(cap + 8);
    }
    pci_cfg_write16(bus, dev, fn, data_off, (uint16_t)msi_compose_data(vector));
    ctrl &= (uint16_t)~(7u << MSI_CTRL_MME_SHIFT);
    ctrl |= (uint16_t)(log2c << MSI_CTRL_MME_SHIFT) | MSI_CTRL_ENABLE;
    pci_cfg_write16(bus, dev, fn, (uint8_t)(cap + 2), ctrl);
    intx_disable(bus, dev, fn);
    return 0;
}

void msi_disable(uint8_t bus, uint8_t dev, uint8_t fn) {
    uint8_t cap = pci_find_cap(bus, dev, fn, PCI_CAP_ID_MSI);
    if (!cap) return;
    uint16_t ctrl = pci_cfg_read16(bus, dev, fn, (uint8_t)(cap + 2));
    pci_cfg_write16(bus, dev, fn, (uint8_t)(cap + 2), (uint16_t)(ctrl & ~MSI_CTRL_ENABLE));
}

unsigned msix_table_size(uint8_t bus, uint8_t dev, uint8_t fn) {
    uint8_t cap = pci_find_cap(bus, dev, fn, PCI_CAP_ID_MSIX);
    if (!cap) return 0;
    return (pci_cfg_read16(bus, dev, fn, (uint8_t)(cap + 2)) & MSIX_CTRL_SIZE) + 1u;
}

int msix_table_location(uint8_t bus, uint8_t dev, uint8_t fn, int *bir, uint32_t *offset) {
    uint8_t cap = pci_find_cap(bus, dev, fn, PCI_CAP_ID_MSIX);
    if (!cap || !bir || !offset) return -1;
    uint32_t v = pci_cfg_read32(bus, dev, fn, (uint8_t)(cap + 4));
    *bir = (int)(v & 7u);
    *offset = v & ~7u;
    return *bir <= 5 ? 0 : -1;
}

int msix_set_entry(volatile uint32_t *table, unsigned table_size, unsigned idx,
                   uint8_t vector, uint8_t apic_id) {
    if (!table || idx >= table_size) return -1;
    volatile uint32_t *e = table + idx * 4u;
    e[3] |= 1u;                       /* mask while writing */
    e[0] = msi_compose_addr(apic_id);
    e[1] = 0;
    e[2] = msi_compose_data(vector);
    e[3] &= ~1u;                      /* unmask */
    return 0;
}

int msix_mask_entry(volatile uint32_t *table, unsigned table_size, unsigned idx, int masked) {
    if (!table || idx >= table_size) return -1;
    if (masked) table[idx * 4u + 3] |= 1u;
    else table[idx * 4u + 3] &= ~1u;
    return 0;
}

int msix_enable(uint8_t bus, uint8_t dev, uint8_t fn) {
    uint8_t cap = pci_find_cap(bus, dev, fn, PCI_CAP_ID_MSIX);
    if (!cap) return -1;
    uint16_t ctrl = pci_cfg_read16(bus, dev, fn, (uint8_t)(cap + 2));
    ctrl = (uint16_t)((ctrl | MSIX_CTRL_ENABLE) & ~MSIX_CTRL_FMASK);
    pci_cfg_write16(bus, dev, fn, (uint8_t)(cap + 2), ctrl);
    intx_disable(bus, dev, fn);
    return 0;
}

int msix_pending_bit(volatile uint32_t *pending, unsigned table_size, unsigned idx) {
    if (!pending || idx >= table_size) return -1;
    return (pending[idx / 32] >> (idx % 32)) & 1u;
}
