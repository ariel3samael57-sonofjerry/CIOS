#pragma once
/* DRIVERS D4 slice A: MSI / MSI-X vector allocator and capability
 * programming (x86_64 LAPIC message format). Portable C11 on top of the
 * pci_cfg_* accessors in pci.h; MSI-X tables are passed in as an already
 * mapped MMIO pointer so this file never maps memory itself. */
#include <stdint.h>

#define MSI_VEC_FIRST 0x40u   /* below: exceptions, legacy IRQs, IPIs */
#define MSI_VEC_LAST  0xEFu   /* above: LAPIC timer / spurious / error */
#define MSI_VEC_COUNT (MSI_VEC_LAST - MSI_VEC_FIRST + 1u)

#define PCI_CAP_ID_MSI  0x05
#define PCI_CAP_ID_MSIX 0x11

#define MSI_ADDR_BASE 0xFEE00000u

/* ---- vector allocator (bitmap over MSI_VEC_FIRST..MSI_VEC_LAST) ---- */
void msi_vec_reset(void);
/* Allocate `count` contiguous vectors (1..32, power of two for MSI
 * multi-message), aligned to `count`. Returns the first vector or -1. */
int  msi_vec_alloc(unsigned count);
/* Free a block returned by msi_vec_alloc. Returns 0, or -1 if any vector in
 * the range was not allocated (nothing is freed in that case). */
int  msi_vec_free(unsigned first, unsigned count);
unsigned msi_vec_free_count(void);

/* ---- message composition ---- */
uint32_t msi_compose_addr(uint8_t dest_apic_id);           /* physical, no redirection hint */
uint32_t msi_compose_data(uint8_t vector);                 /* fixed delivery, edge */

/* ---- capability helpers ---- */
/* Offset of capability `id` in config space, or 0 if absent. */
uint8_t pci_find_cap(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t id);

/* Program and enable plain MSI with `count` vectors starting at `vector`
 * (count must be a power of two the device supports). Disables INTx.
 * Returns 0, -1 no MSI cap, -2 bad count / unsupported multi-message. */
int msi_enable(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t vector, unsigned count, uint8_t apic_id);
void msi_disable(uint8_t bus, uint8_t dev, uint8_t fn);

/* MSI-X: table size (entries) from the capability, or 0 if absent. */
unsigned msix_table_size(uint8_t bus, uint8_t dev, uint8_t fn);
/* Table location: BAR index (0..5) and byte offset. Returns 0 or -1. */
int msix_table_location(uint8_t bus, uint8_t dev, uint8_t fn, int *bir, uint32_t *offset);
/* Write entry `idx` of a mapped MSI-X table (16-byte entries) and unmask it. */
int msix_set_entry(volatile uint32_t *table, unsigned table_size, unsigned idx,
                   uint8_t vector, uint8_t apic_id);
int msix_mask_entry(volatile uint32_t *table, unsigned table_size, unsigned idx, int masked);
/* Enable MSI-X (function mask cleared) and disable INTx. Returns 0 or -1. */
int msix_enable(uint8_t bus, uint8_t dev, uint8_t fn);
