#pragma once
#include <stdint.h>

/*
 * Modern (virtio 1.x) virtio-over-PCI transport, slice A of D11:
 * capability discovery and feature negotiation through FEATURES_OK.
 * Hardware access goes through small ops tables so the logic runs on the
 * host (tests/virtio-pci.sh) and in the kernel with the same code.
 */

#define VIRTIO_PCI_VENDOR 0x1AF4u

/* PCI config space */
#define VIRTIO_PCI_CFG_STATUS 0x06u
#define VIRTIO_PCI_STATUS_CAP_LIST 0x0010u
#define VIRTIO_PCI_CFG_CAP_PTR 0x34u
#define VIRTIO_PCI_CAP_VENDOR 0x09u

/* struct virtio_pci_cap cfg_type values */
#define VIRTIO_PCI_CAP_COMMON_CFG 1u
#define VIRTIO_PCI_CAP_NOTIFY_CFG 2u
#define VIRTIO_PCI_CAP_ISR_CFG 3u
#define VIRTIO_PCI_CAP_DEVICE_CFG 4u
#define VIRTIO_PCI_CAP_PCI_CFG 5u

/* common configuration structure offsets */
#define VIRTIO_COMMON_DFSELECT 0x00u
#define VIRTIO_COMMON_DF 0x04u
#define VIRTIO_COMMON_GFSELECT 0x08u
#define VIRTIO_COMMON_GF 0x0Cu
#define VIRTIO_COMMON_NUMQ 0x12u
#define VIRTIO_COMMON_STATUS 0x14u

/* device status bits */
#define VIRTIO_STATUS_ACK 0x01u
#define VIRTIO_STATUS_DRIVER 0x02u
#define VIRTIO_STATUS_DRIVER_OK 0x04u
#define VIRTIO_STATUS_FEATURES_OK 0x08u
#define VIRTIO_STATUS_FAILED 0x80u

/* feature bit 32 */
#define VIRTIO_F_VERSION_1 (1ull << 32)

#define VIRTIO_PCI_MAX_CAPS 48u
#define VIRTIO_RESET_SPINS 1000u

/* return codes */
#define VIRTIO_OK 0
#define VIRTIO_ERR_NO_CAPS (-1)
#define VIRTIO_ERR_MISSING_CAP (-2)
#define VIRTIO_ERR_BAD_CAP (-3)
#define VIRTIO_ERR_RESET (-4)
#define VIRTIO_ERR_NO_VERSION_1 (-5)
#define VIRTIO_ERR_FEATURES_REJECTED (-6)

struct virtio_pci_region {
    uint8_t bar;
    uint32_t offset;
    uint32_t length;
    uint8_t present;
};

struct virtio_pci_caps {
    struct virtio_pci_region common;
    struct virtio_pci_region notify;
    struct virtio_pci_region isr;
    struct virtio_pci_region device;
    uint32_t notify_off_multiplier;
};

/* PCI config space access (one device). */
struct virtio_pci_cfg_ops {
    uint8_t (*read8)(void *ctx, uint8_t off);
    uint16_t (*read16)(void *ctx, uint8_t off);
    uint32_t (*read32)(void *ctx, uint8_t off);
};

/* MMIO access to the common configuration structure. */
struct virtio_common_ops {
    uint8_t (*read8)(void *ctx, uint32_t off);
    uint32_t (*read32)(void *ctx, uint32_t off);
    void (*write8)(void *ctx, uint32_t off, uint8_t v);
    void (*write32)(void *ctx, uint32_t off, uint32_t v);
};

/* Walk the PCI capability list and record the four mandatory regions. */
int virtio_pci_caps_parse(const struct virtio_pci_cfg_ops *ops, void *ctx,
                          struct virtio_pci_caps *out);

/* Reset, ACK, DRIVER, negotiate (wanted & offered, plus VERSION_1), set
 * FEATURES_OK and confirm the device kept it. On success the accepted
 * feature set is stored in *accepted and the status is left at
 * ACK|DRIVER|FEATURES_OK (DRIVER_OK is set after queue setup). */
int virtio_pci_negotiate(const struct virtio_common_ops *ops, void *ctx,
                         uint64_t wanted, uint64_t *accepted);

/* Address of a queue's notify doorbell inside the notify region. */
uint32_t virtio_pci_notify_offset(const struct virtio_pci_caps *caps,
                                  uint16_t queue_notify_off);
