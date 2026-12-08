#include "include/virtio_pci.h"

static int region_ok(const struct virtio_pci_region *r) {
    return r->present != 0;
}

static void region_fill(struct virtio_pci_region *r, uint8_t bar,
                        uint32_t offset, uint32_t length) {
    r->bar = bar;
    r->offset = offset;
    r->length = length;
    r->present = 1;
}

int virtio_pci_caps_parse(const struct virtio_pci_cfg_ops *ops, void *ctx,
                          struct virtio_pci_caps *out) {
    uint16_t status;
    uint8_t ptr;
    unsigned guard;

    out->common.present = 0;
    out->notify.present = 0;
    out->isr.present = 0;
    out->device.present = 0;
    out->notify_off_multiplier = 0;

    status = ops->read16(ctx, VIRTIO_PCI_CFG_STATUS);
    if ((status & VIRTIO_PCI_STATUS_CAP_LIST) == 0u) return VIRTIO_ERR_NO_CAPS;

    ptr = (uint8_t)(ops->read8(ctx, VIRTIO_PCI_CFG_CAP_PTR) & 0xFCu);
    for (guard = 0; ptr != 0u && guard < VIRTIO_PCI_MAX_CAPS; guard++) {
        uint8_t id;
        uint8_t next;
        if (ptr < 0x40u) return VIRTIO_ERR_BAD_CAP;
        id = ops->read8(ctx, ptr);
        next = (uint8_t)(ops->read8(ctx, (uint8_t)(ptr + 1u)) & 0xFCu);
        if (id == VIRTIO_PCI_CAP_VENDOR) {
            uint8_t len = ops->read8(ctx, (uint8_t)(ptr + 2u));
            uint8_t type = ops->read8(ctx, (uint8_t)(ptr + 3u));
            if (len < 16u) return VIRTIO_ERR_BAD_CAP;
            if (type >= VIRTIO_PCI_CAP_COMMON_CFG && type <= VIRTIO_PCI_CAP_DEVICE_CFG) {
                uint8_t bar = ops->read8(ctx, (uint8_t)(ptr + 4u));
                uint32_t offset = ops->read32(ctx, (uint8_t)(ptr + 8u));
                uint32_t length = ops->read32(ctx, (uint8_t)(ptr + 12u));
                if (bar > 5u) return VIRTIO_ERR_BAD_CAP;
                /* the first capability of each type wins */
                if (type == VIRTIO_PCI_CAP_COMMON_CFG && !region_ok(&out->common)) {
                    region_fill(&out->common, bar, offset, length);
                } else if (type == VIRTIO_PCI_CAP_NOTIFY_CFG && !region_ok(&out->notify)) {
                    if (len < 20u) return VIRTIO_ERR_BAD_CAP;
                    region_fill(&out->notify, bar, offset, length);
                    out->notify_off_multiplier = ops->read32(ctx, (uint8_t)(ptr + 16u));
                } else if (type == VIRTIO_PCI_CAP_ISR_CFG && !region_ok(&out->isr)) {
                    region_fill(&out->isr, bar, offset, length);
                } else if (type == VIRTIO_PCI_CAP_DEVICE_CFG && !region_ok(&out->device)) {
                    region_fill(&out->device, bar, offset, length);
                }
            }
        }
        ptr = next;
    }

    if (!region_ok(&out->common) || !region_ok(&out->notify) ||
        !region_ok(&out->isr) || !region_ok(&out->device)) {
        return VIRTIO_ERR_MISSING_CAP;
    }
    return VIRTIO_OK;
}

static uint64_t read_device_features(const struct virtio_common_ops *ops, void *ctx) {
    uint64_t lo;
    uint64_t hi;
    ops->write32(ctx, VIRTIO_COMMON_DFSELECT, 0u);
    lo = ops->read32(ctx, VIRTIO_COMMON_DF);
    ops->write32(ctx, VIRTIO_COMMON_DFSELECT, 1u);
    hi = ops->read32(ctx, VIRTIO_COMMON_DF);
    return lo | (hi << 32);
}

static void write_driver_features(const struct virtio_common_ops *ops, void *ctx, uint64_t f) {
    ops->write32(ctx, VIRTIO_COMMON_GFSELECT, 0u);
    ops->write32(ctx, VIRTIO_COMMON_GF, (uint32_t)f);
    ops->write32(ctx, VIRTIO_COMMON_GFSELECT, 1u);
    ops->write32(ctx, VIRTIO_COMMON_GF, (uint32_t)(f >> 32));
}

int virtio_pci_negotiate(const struct virtio_common_ops *ops, void *ctx,
                         uint64_t wanted, uint64_t *accepted) {
    uint64_t offered;
    uint64_t chosen;
    uint8_t status;
    unsigned i;

    ops->write8(ctx, VIRTIO_COMMON_STATUS, 0u);
    for (i = 0; i < VIRTIO_RESET_SPINS; i++) {
        if (ops->read8(ctx, VIRTIO_COMMON_STATUS) == 0u) break;
    }
    if (i == VIRTIO_RESET_SPINS) return VIRTIO_ERR_RESET;

    status = VIRTIO_STATUS_ACK;
    ops->write8(ctx, VIRTIO_COMMON_STATUS, status);
    status = (uint8_t)(status | VIRTIO_STATUS_DRIVER);
    ops->write8(ctx, VIRTIO_COMMON_STATUS, status);

    offered = read_device_features(ops, ctx);
    if ((offered & VIRTIO_F_VERSION_1) == 0u) {
        ops->write8(ctx, VIRTIO_COMMON_STATUS, (uint8_t)(status | VIRTIO_STATUS_FAILED));
        return VIRTIO_ERR_NO_VERSION_1;
    }
    chosen = (offered & wanted) | VIRTIO_F_VERSION_1;
    write_driver_features(ops, ctx, chosen);

    status = (uint8_t)(status | VIRTIO_STATUS_FEATURES_OK);
    ops->write8(ctx, VIRTIO_COMMON_STATUS, status);
    if ((ops->read8(ctx, VIRTIO_COMMON_STATUS) & VIRTIO_STATUS_FEATURES_OK) == 0u) {
        ops->write8(ctx, VIRTIO_COMMON_STATUS, (uint8_t)(status | VIRTIO_STATUS_FAILED));
        return VIRTIO_ERR_FEATURES_REJECTED;
    }
    *accepted = chosen;
    return VIRTIO_OK;
}

uint32_t virtio_pci_notify_offset(const struct virtio_pci_caps *caps,
                                  uint16_t queue_notify_off) {
    return caps->notify.offset + (uint32_t)queue_notify_off * caps->notify_off_multiplier;
}
