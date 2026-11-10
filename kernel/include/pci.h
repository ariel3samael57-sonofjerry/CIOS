#pragma once
#include <stdint.h>

/* x86 PCI config via 0xCF8/0xCFC */
uint32_t pci_cfg_read32(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t off);
uint16_t pci_cfg_read16(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t off);
uint8_t  pci_cfg_read8(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t off);
void     pci_cfg_write32(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t off, uint32_t v);
void     pci_cfg_write16(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t off, uint16_t v);
void     pci_cfg_write8(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t off, uint8_t v);

/* Enable memory + bus master on a device */
void pci_enable_bus_master(uint8_t bus, uint8_t dev, uint8_t fn);

/* Read BAR (memory, 32-bit). Returns physical base or 0. */
uint64_t pci_bar_addr(uint8_t bus, uint8_t dev, uint8_t fn, int bar);
