#include "include/pci.h"

#define PCI_CAP_MSIX 0x11
#if defined(__x86_64__) || defined(__amd64__)

static inline void outl(uint16_t port, uint32_t val) {
    __asm__ volatile ("outl %0, %1" : : "a"(val), "Nd"(port));
}
static inline uint32_t inl(uint16_t port) {
    uint32_t v;
    __asm__ volatile ("inl %1, %0" : "=a"(v) : "Nd"(port));
    return v;
}

static uint32_t pci_addr(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t off) {
    return (1u << 31) |
           ((uint32_t)bus << 16) |
           ((uint32_t)(dev & 0x1f) << 11) |
           ((uint32_t)(fn & 7) << 8) |
           (uint32_t)(off & 0xfc);
}

uint32_t pci_cfg_read32(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t off) {
    outl(0xCF8, pci_addr(bus, dev, fn, off));
    return inl(0xCFC);
}

uint16_t pci_cfg_read16(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t off) {
    uint32_t v = pci_cfg_read32(bus, dev, fn, off & 0xfc);
    return (uint16_t)(v >> ((off & 2) * 8));
}

uint8_t pci_cfg_read8(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t off) {
    uint32_t v = pci_cfg_read32(bus, dev, fn, off & 0xfc);
    return (uint8_t)(v >> ((off & 3) * 8));
}

void pci_cfg_write32(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t off, uint32_t v) {
    outl(0xCF8, pci_addr(bus, dev, fn, off));
    outl(0xCFC, v);
}

void pci_cfg_write16(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t off, uint16_t v) {
    uint32_t cur = pci_cfg_read32(bus, dev, fn, off & 0xfc);
    uint32_t shift = (off & 2) * 8;
    cur &= ~(0xffffu << shift);
    cur |= ((uint32_t)v) << shift;
    pci_cfg_write32(bus, dev, fn, off & 0xfc, cur);
}

void pci_cfg_write8(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t off, uint8_t v) {
    uint32_t cur = pci_cfg_read32(bus, dev, fn, off & 0xfc);
    uint32_t shift = (off & 3) * 8;
    cur &= ~(0xffu << shift);
    cur |= ((uint32_t)v) << shift;
    pci_cfg_write32(bus, dev, fn, off & 0xfc, cur);
}

uint32_t pci_ecam_read32(uintptr_t mcfg, uint8_t bus, uint8_t dev, uint8_t fn, uint8_t off) {
    volatile uint32_t *p = (volatile uint32_t *)(mcfg + ((bus << 20) | (dev << 15) | (fn << 12) | (off & 0xfc)));
    return *p;
}

void pci_ecam_write32(uintptr_t mcfg, uint8_t bus, uint8_t dev, uint8_t fn, uint8_t off, uint32_t v) {
    volatile uint32_t *p = (volatile uint32_t *)(mcfg + ((bus << 20) | (dev << 15) | (fn << 12) | (off & 0xfc)));
    *p = v;
}

void pci_enable_bus_master(uint8_t bus, uint8_t dev, uint8_t fn) {
    uint16_t cmd = pci_cfg_read16(bus, dev, fn, 0x04);
    cmd |= 0x06; /* Memory Space + Bus Master */
    pci_cfg_write16(bus, dev, fn, 0x04, cmd);
}

uint64_t pci_bar_addr(uint8_t bus, uint8_t dev, uint8_t fn, int bar) {
    if (bar < 0 || bar > 5) return 0;
    uint8_t off = (uint8_t)(0x10 + bar * 4);
    uint32_t barv = pci_cfg_read32(bus, dev, fn, off);
    if (barv & 1)
        return 0; /* I/O BAR — not used for virtio-modern */
    /* 32-bit memory BAR */
    return (uint64_t)(barv & 0xFFFFFFF0u);
}

#else
/* Non-x86 stubs */
uint32_t pci_cfg_read32(uint8_t b, uint8_t d, uint8_t f, uint8_t o) {
    (void)b; (void)d; (void)f; (void)o; return 0xffffffffu;
}
uint16_t pci_cfg_read16(uint8_t b, uint8_t d, uint8_t f, uint8_t o) {
    (void)b; (void)d; (void)f; (void)o; return 0xffff;
}
uint8_t pci_cfg_read8(uint8_t b, uint8_t d, uint8_t f, uint8_t o) {
    (void)b; (void)d; (void)f; (void)o; return 0xff;
}
void pci_cfg_write32(uint8_t b, uint8_t d, uint8_t f, uint8_t o, uint32_t v) {
    (void)b; (void)d; (void)f; (void)o; (void)v;
}
void pci_cfg_write16(uint8_t b, uint8_t d, uint8_t f, uint8_t o, uint16_t v) {
    (void)b; (void)d; (void)f; (void)o; (void)v;
}
void pci_cfg_write8(uint8_t b, uint8_t d, uint8_t f, uint8_t o, uint8_t v) {
    (void)b; (void)d; (void)f; (void)o; (void)v;
}
void pci_enable_bus_master(uint8_t b, uint8_t d, uint8_t f) {
    (void)b; (void)d; (void)f;
}
uint64_t pci_bar_addr(uint8_t b, uint8_t d, uint8_t f, int bar) {
    (void)b; (void)d; (void)f; (void)bar; return 0;
}
#endif
