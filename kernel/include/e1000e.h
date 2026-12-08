#pragma once
#include <stdint.h>

/*
 * Intel e1000e (82574 core, I219 bench ids), slice A of D12:
 * PCI probe, BAR decode, MAC read (RAL/RAH with EEPROM fallback), device
 * reset and link init. Register access goes through an ops table so the
 * logic runs on the host (tests/e1000e.sh) and in the kernel unchanged.
 */

#define E1000E_VENDOR 0x8086u

/* registers */
#define E1000E_CTRL 0x0000u
#define E1000E_STATUS 0x0008u
#define E1000E_EERD 0x0014u
#define E1000E_ICR 0x00C0u
#define E1000E_IMC 0x00D8u
#define E1000E_RAL0 0x5400u
#define E1000E_RAH0 0x5404u

/* CTRL bits */
#define E1000E_CTRL_LRST (1u << 3)
#define E1000E_CTRL_ASDE (1u << 5)
#define E1000E_CTRL_SLU (1u << 6)
#define E1000E_CTRL_ILOS (1u << 7)
#define E1000E_CTRL_RST (1u << 26)
#define E1000E_CTRL_PHY_RST (1u << 31)

#define E1000E_STATUS_LU (1u << 1)
#define E1000E_RAH_AV (1u << 31)
#define E1000E_EERD_START (1u << 0)
#define E1000E_EERD_DONE (1u << 1)

#define E1000E_SPINS 1000u

/* return codes */
#define E1000E_OK 0
#define E1000E_ERR_NOT_MEM_BAR (-1)
#define E1000E_ERR_NO_MAC (-2)
#define E1000E_ERR_EEPROM_TIMEOUT (-3)
#define E1000E_ERR_RESET_TIMEOUT (-4)
#define E1000E_ERR_NO_LINK (-5)

struct e1000e_regs_ops {
    uint32_t (*read)(void *ctx, uint32_t reg);
    void (*write)(void *ctx, uint32_t reg, uint32_t value);
};

/* 1 when (vendor, device) is a supported 82574 or I219 part. */
int e1000e_pci_match(uint16_t vendor, uint16_t device);

/* Decode BAR0 (low and high dwords) into a physical base. */
int e1000e_bar_decode(uint32_t bar_lo, uint32_t bar_hi, uint64_t *base);

/* Read the station address: RAL0/RAH0 if valid, otherwise EEPROM words 0..2. */
int e1000e_read_mac(const struct e1000e_regs_ops *ops, void *ctx, uint8_t mac[6]);

/* Mask interrupts, issue a device reset, wait for it to complete. */
int e1000e_reset(const struct e1000e_regs_ops *ops, void *ctx);

/* Force link up with auto speed detect; returns E1000E_OK when STATUS.LU is set. */
int e1000e_link_init(const struct e1000e_regs_ops *ops, void *ctx);
