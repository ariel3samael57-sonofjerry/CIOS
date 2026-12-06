/* Modern virtio PCI transport (virtio 1.x section 4.1).
 * Job #2502, DRIVERS D11 slice A: vendor capability discovery
 * (common/notify/ISR/device cfg) and feature negotiation up to FEATURES_OK.
 * It uses only pci_cfg_* accessors and MMIO through the BAR identity map, so
 * tests/virtio-pci.sh can drive it against a fake config space. */
#include "include/virtio_pci.h"
#include "include/pci.h"

#define PCI_STATUS        0x06
#define PCI_STATUS_CAPLST 0x10
#define PCI_CAP_PTR       0x34
#define PCI_CAP_ID_VNDR   0x09
#define RESET_SPINS       1000000

uint64_t virtio_pci_bar_base(uint8_t bus, uint8_t dev, uint8_t fn, int bar) {
    if (bar < 0 || bar > 5) return 0;
    uint8_t off = (uint8_t)(0x10 + bar * 4);
    uint32_t lo = pci_cfg_read32(bus, dev, fn, off);
    if (lo & 1u) return 0;                         /* I/O BAR */
    uint64_t base = lo & 0xFFFFFFF0u;
    if (((lo >> 1) & 3u) == 2u) {                  /* 64-bit memory BAR */
        if (bar == 5) return 0;
        base |= (uint64_t)pci_cfg_read32(bus, dev, fn, (uint8_t)(off + 4)) << 32;
    }
    return base;
}

int virtio_pci_find_caps(struct virtio_pci_dev *d, uint8_t bus, uint8_t dev, uint8_t fn) {
    d->bus = bus; d->dev = dev; d->fn = fn;
    d->common = 0; d->notify_base = 0; d->isr = 0; d->device_cfg = 0;
    d->notify_off_multiplier = 0; d->device_cfg_len = 0;
    d->caps_found = 0; d->features = 0;

    if (!(pci_cfg_read16(bus, dev, fn, PCI_STATUS) & PCI_STATUS_CAPLST))
        return VIRTIO_PCI_ENOCAPLIST;

    uint8_t ptr = pci_cfg_read8(bus, dev, fn, PCI_CAP_PTR) & 0xFC;
    for (int guard = 0; ptr >= 0x40 && guard < 48; guard++) {
        uint8_t id   = pci_cfg_read8(bus, dev, fn, ptr);
        uint8_t next = pci_cfg_read8(bus, dev, fn, (uint8_t)(ptr + 1)) & 0xFC;
        if (id == PCI_CAP_ID_VNDR) {
            uint8_t type = pci_cfg_read8(bus, dev, fn, (uint8_t)(ptr + 3));
            uint8_t bar  = pci_cfg_read8(bus, dev, fn, (uint8_t)(ptr + 4));
            uint32_t off = pci_cfg_read32(bus, dev, fn, (uint8_t)(ptr + 8));
            uint32_t len = pci_cfg_read32(bus, dev, fn, (uint8_t)(ptr + 12));
            /* Only the first cap of each type is used (spec: driver SHOULD
             * use the first one it can). PCI_CFG access caps are skipped. */
            if (type >= VIRTIO_PCI_CAP_COMMON_CFG && type <= VIRTIO_PCI_CAP_DEVICE_CFG &&
                !(d->caps_found & (1u << type))) {
                uint64_t base = bar <= 5 ? virtio_pci_bar_base(bus, dev, fn, bar) : 0;
                if (!base)
                    return VIRTIO_PCI_EBAR;
                uintptr_t addr = (uintptr_t)(base + off);
                switch (type) {
                case VIRTIO_PCI_CAP_COMMON_CFG:
                    if (len < sizeof(struct virtio_pci_common_cfg)) return VIRTIO_PCI_EBAR;
                    d->common = (volatile struct virtio_pci_common_cfg *)addr;
                    break;
                case VIRTIO_PCI_CAP_NOTIFY_CFG:
                    d->notify_base = (volatile uint8_t *)addr;
                    d->notify_off_multiplier = pci_cfg_read32(bus, dev, fn, (uint8_t)(ptr + 16));
                    break;
                case VIRTIO_PCI_CAP_ISR_CFG:
                    d->isr = (volatile uint8_t *)addr;
                    break;
                case VIRTIO_PCI_CAP_DEVICE_CFG:
                    d->device_cfg = (volatile uint8_t *)addr;
                    d->device_cfg_len = len;
                    break;
                }
                d->caps_found |= 1u << type;
            }
        }
        if (next == ptr) break;                    /* self-loop guard */
        ptr = next;
    }
    return d->common ? 0 : VIRTIO_PCI_ENOCOMMON;
}

static uint64_t read_device_features(volatile struct virtio_pci_common_cfg *c) {
    c->device_feature_select = 0;
    uint64_t lo = c->device_feature;
    c->device_feature_select = 1;
    uint64_t hi = c->device_feature;
    return lo | (hi << 32);
}

static void write_driver_features(volatile struct virtio_pci_common_cfg *c, uint64_t f) {
    c->driver_feature_select = 0;
    c->driver_feature = (uint32_t)f;
    c->driver_feature_select = 1;
    c->driver_feature = (uint32_t)(f >> 32);
}

int virtio_pci_negotiate(struct virtio_pci_dev *d, uint64_t wanted) {
    volatile struct virtio_pci_common_cfg *c = d->common;
    if (!c) return VIRTIO_PCI_ENOCOMMON;

    /* 3.1.1 step 1: reset, then wait for the device to read back 0 */
    c->device_status = 0;
    int spins = 0;
    while (c->device_status != 0) {
        if (++spins > RESET_SPINS) return VIRTIO_PCI_ERESET;
    }
    /* steps 2-3 */
    c->device_status = VIRTIO_STATUS_ACK;
    c->device_status = VIRTIO_STATUS_ACK | VIRTIO_STATUS_DRIVER;

    /* step 4: read offered features, accept the intersection */
    uint64_t offered = read_device_features(c);
    uint64_t v1 = 1ull << VIRTIO_F_VERSION_1;
    if (!(offered & v1)) {
        c->device_status = c->device_status | VIRTIO_STATUS_FAILED;
        return VIRTIO_PCI_ENOVERSION1;
    }
    uint64_t accept = (wanted | v1) & offered;
    write_driver_features(c, accept);

    /* steps 5-6: FEATURES_OK and re-read to confirm the device accepted */
    c->device_status = VIRTIO_STATUS_ACK | VIRTIO_STATUS_DRIVER | VIRTIO_STATUS_FEATURES_OK;
    if (!(c->device_status & VIRTIO_STATUS_FEATURES_OK)) {
        c->device_status = c->device_status | VIRTIO_STATUS_FAILED;
        return VIRTIO_PCI_EFEATURES;
    }
    d->features = accept;
    return 0;
}

volatile uint16_t *virtio_pci_notify_addr(const struct virtio_pci_dev *d, uint16_t q_notify_off) {
    if (!d->notify_base) return 0;
    return (volatile uint16_t *)(d->notify_base +
                                 (uintptr_t)q_notify_off * d->notify_off_multiplier);
}
