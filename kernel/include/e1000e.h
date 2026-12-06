#pragma once
/* DRIVERS D12 slice A: Intel e1000e (82574L, I217/I218/I219) - PCI probe,
 * BAR0 MMIO map, MAC address read (RAL/RAH with EEPROM/NVM fallback),
 * device reset and link bring-up. TX/RX rings are slice B.
 * Register access goes through e1000e_ops so host tests can supply a fake
 * register file; the kernel default does volatile 32-bit MMIO. */
#include <stdint.h>

#define E1000E_VENDOR_INTEL 0x8086

/* Register offsets (82574 datasheet / I219 shares the legacy layout). */
#define E1000E_CTRL    0x0000
#define E1000E_STATUS  0x0008
#define E1000E_EERD    0x0014
#define E1000E_ICR     0x00C0
#define E1000E_IMC     0x00D8
#define E1000E_RAL0    0x5400
#define E1000E_RAH0    0x5404

#define E1000E_CTRL_FD      (1u << 0)
#define E1000E_CTRL_LRST    (1u << 3)
#define E1000E_CTRL_ASDE    (1u << 5)
#define E1000E_CTRL_SLU     (1u << 6)
#define E1000E_CTRL_ILOS    (1u << 7)
#define E1000E_CTRL_RST     (1u << 26)
#define E1000E_CTRL_PHY_RST (1u << 31)

#define E1000E_STATUS_FD    (1u << 0)
#define E1000E_STATUS_LU    (1u << 1)
#define E1000E_STATUS_SPEED_SHIFT 6

#define E1000E_EERD_START   (1u << 0)
#define E1000E_EERD_DONE    (1u << 1)
#define E1000E_EERD_ADDR_SHIFT 2
#define E1000E_EERD_DATA_SHIFT 16

#define E1000E_RAH_AV       (1u << 31)

struct e1000e_ops {
    uint32_t (*rd)(void *ctx, uint32_t reg);
    void     (*wr)(void *ctx, uint32_t reg, uint32_t val);
    void     (*delay)(void *ctx, unsigned us);   /* may be NULL: busy loop count only */
    void      *ctx;
};

struct e1000e_dev {
    uint8_t  bus, dev, fn;
    uint16_t device_id;
    uint64_t mmio_phys;
    struct e1000e_ops ops;
    uint8_t  mac[6];
    int      mac_from_nvm;   /* 1 when RAL/RAH were empty and NVM words 0..2 were used */
    int      link_up;
    unsigned speed_mbps;     /* 10 / 100 / 1000, 0 if link down */
    int      full_duplex;
};

/* 1 if (vendor, device) is a supported e1000e part. */
int e1000e_supported(uint16_t vendor, uint16_t device);

/* Scan PCI bus 0..255 for the first supported part; fill bus/dev/fn,
 * device_id and the BAR0 physical address (32- or 64-bit memory BAR).
 * Returns 0, or -1 if none found / BAR0 is not memory. */
int e1000e_probe(struct e1000e_dev *d);

/* Read one 16-bit NVM word through EERD. Returns 0 or -1 on timeout. */
int e1000e_nvm_read(struct e1000e_dev *d, uint16_t word, uint16_t *out);

/* Fill d->mac from RAL0/RAH0 (when Address Valid) else NVM words 0..2,
 * and write it back to RAL0/RAH0 with AV set. Rejects all-zero,
 * all-ones and multicast addresses. Returns 0 or -1. */
int e1000e_read_mac(struct e1000e_dev *d);

/* Mask interrupts, global reset (CTRL.RST, self-clearing), mask again,
 * clear pending ICR. Returns 0 or -1 if RST never clears. */
int e1000e_reset(struct e1000e_dev *d);

/* Set link up (SLU + ASDE, clear LRST/PHY_RST/ILOS) and poll STATUS.LU
 * for up to `polls` iterations. Fills link_up/speed/duplex. Returns 1 if
 * link is up, 0 if still down (not an error: cable may be unplugged). */
int e1000e_link_init(struct e1000e_dev *d, unsigned polls);

/* Full slice-A bring-up: ops must already be set (kernel: e1000e_use_mmio). */
int e1000e_bringup(struct e1000e_dev *d);

/* Kernel default ops: volatile MMIO at d->mmio_phys (identity mapped). */
void e1000e_use_mmio(struct e1000e_dev *d);
