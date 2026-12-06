/* Modern (virtio 1.x) PCI transport: capability discovery and feature
 * negotiation. Job #2502, DRIVERS D11 slice A. Virtqueue setup is slice B. */
#pragma once
#include <stdint.h>

/* Vendor-specific PCI capability (cap id 0x09) cfg_type values, virtio 1.x 4.1.4 */
#define VIRTIO_PCI_CAP_COMMON_CFG 1
#define VIRTIO_PCI_CAP_NOTIFY_CFG 2
#define VIRTIO_PCI_CAP_ISR_CFG    3
#define VIRTIO_PCI_CAP_DEVICE_CFG 4
#define VIRTIO_PCI_CAP_PCI_CFG    5

/* device_status bits */
#define VIRTIO_STATUS_ACK         1u
#define VIRTIO_STATUS_DRIVER      2u
#define VIRTIO_STATUS_DRIVER_OK   4u
#define VIRTIO_STATUS_FEATURES_OK 8u
#define VIRTIO_STATUS_NEEDS_RESET 64u
#define VIRTIO_STATUS_FAILED      128u

#define VIRTIO_F_VERSION_1        32   /* feature bit number */

/* virtio 1.x 4.1.4.3 common configuration layout (little-endian MMIO) */
struct virtio_pci_common_cfg {
    uint32_t device_feature_select;    /* 0x00 rw */
    uint32_t device_feature;           /* 0x04 ro */
    uint32_t driver_feature_select;    /* 0x08 rw */
    uint32_t driver_feature;           /* 0x0C rw */
    uint16_t msix_config;              /* 0x10 */
    uint16_t num_queues;               /* 0x12 ro */
    uint8_t  device_status;            /* 0x14 */
    uint8_t  config_generation;        /* 0x15 ro */
    uint16_t queue_select;             /* 0x16 */
    uint16_t queue_size;               /* 0x18 */
    uint16_t queue_msix_vector;        /* 0x1A */
    uint16_t queue_enable;             /* 0x1C */
    uint16_t queue_notify_off;         /* 0x1E ro */
    uint64_t queue_desc;               /* 0x20 */
    uint64_t queue_driver;             /* 0x28 */
    uint64_t queue_device;             /* 0x30 */
} __attribute__((packed));

struct virtio_pci_dev {
    uint8_t bus, dev, fn;
    volatile struct virtio_pci_common_cfg *common;
    volatile uint8_t *notify_base;
    uint32_t notify_off_multiplier;
    volatile uint8_t *isr;
    volatile uint8_t *device_cfg;
    uint32_t device_cfg_len;
    uint32_t caps_found;               /* bit (1 << cfg_type) per cap found */
    uint64_t features;                 /* negotiated features */
};

/* Errors (negative) */
#define VIRTIO_PCI_ENOCAPLIST  -1      /* status.cap_list not set */
#define VIRTIO_PCI_ENOCOMMON   -2      /* no common cfg cap (legacy-only device) */
#define VIRTIO_PCI_EBAR        -3      /* cap points at an unusable BAR */
#define VIRTIO_PCI_ENOVERSION1 -4      /* device does not offer VERSION_1 */
#define VIRTIO_PCI_EFEATURES   -5      /* device cleared FEATURES_OK */
#define VIRTIO_PCI_ERESET      -6      /* reset did not complete */

/* Physical base of a memory BAR, 32- or 64-bit; 0 for I/O or unset BARs. */
uint64_t virtio_pci_bar_base(uint8_t bus, uint8_t dev, uint8_t fn, int bar);

/* Walk the capability list and fill common/notify/isr/device_cfg.
 * Addresses are identity-mapped physical (BAR base + cap offset).
 * Returns 0 or a VIRTIO_PCI_E* code. */
int virtio_pci_find_caps(struct virtio_pci_dev *d, uint8_t bus, uint8_t dev, uint8_t fn);

/* Reset, ACK, DRIVER, then negotiate wanted & offered features (VERSION_1 is
 * always required and added), FEATURES_OK, and verify the device kept it.
 * On failure, sets FAILED. Returns 0 or a VIRTIO_PCI_E* code. */
int virtio_pci_negotiate(struct virtio_pci_dev *d, uint64_t wanted);

/* Address to write a queue index to for queue `q_notify_off`. */
volatile uint16_t *virtio_pci_notify_addr(const struct virtio_pci_dev *d, uint16_t q_notify_off);
