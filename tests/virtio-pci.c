#include "virtio_pci.h"
#include <stdio.h>
#include <string.h>

/* simulated PCI config space */
struct cfg { uint8_t b[256]; };
static uint8_t c8(void *c, uint8_t o) { return ((struct cfg *)c)->b[o]; }
static uint16_t c16(void *c, uint8_t o) {
    struct cfg *x = c;
    return (uint16_t)(x->b[o] | (x->b[o + 1] << 8));
}
static uint32_t c32(void *c, uint8_t o) {
    struct cfg *x = c;
    return (uint32_t)x->b[o] | ((uint32_t)x->b[o + 1] << 8) |
           ((uint32_t)x->b[o + 2] << 16) | ((uint32_t)x->b[o + 3] << 24);
}
static const struct virtio_pci_cfg_ops CFG = { c8, c16, c32 };

static void put32(struct cfg *x, unsigned o, uint32_t v) {
    for (unsigned i = 0; i < 4; i++) x->b[o + i] = (uint8_t)(v >> (8 * i));
}
static void cap(struct cfg *x, unsigned at, unsigned next, unsigned len,
                unsigned type, unsigned bar, uint32_t off, uint32_t length) {
    x->b[at] = VIRTIO_PCI_CAP_VENDOR;
    x->b[at + 1] = (uint8_t)next;
    x->b[at + 2] = (uint8_t)len;
    x->b[at + 3] = (uint8_t)type;
    x->b[at + 4] = (uint8_t)bar;
    put32(x, at + 8, off);
    put32(x, at + 12, length);
}

/* simulated common config + device */
struct dev {
    uint8_t status;
    uint32_t dfsel, gfsel;
    uint64_t offered;
    uint64_t driver;
    int reject_features;
    int stuck_reset;
};
static uint8_t d_r8(void *c, uint32_t o) {
    struct dev *d = c;
    return o == VIRTIO_COMMON_STATUS ? d->status : 0;
}
static uint32_t d_r32(void *c, uint32_t o) {
    struct dev *d = c;
    if (o == VIRTIO_COMMON_DF) return (uint32_t)(d->offered >> (32 * d->dfsel));
    return 0;
}
static void d_w8(void *c, uint32_t o, uint8_t v) {
    struct dev *d = c;
    if (o != VIRTIO_COMMON_STATUS) return;
    if (v == 0 && d->stuck_reset) return;
    if ((v & VIRTIO_STATUS_FEATURES_OK) && d->reject_features) v &= (uint8_t)~VIRTIO_STATUS_FEATURES_OK;
    d->status = v;
}
static void d_w32(void *c, uint32_t o, uint32_t v) {
    struct dev *d = c;
    if (o == VIRTIO_COMMON_DFSELECT) d->dfsel = v;
    else if (o == VIRTIO_COMMON_GFSELECT) d->gfsel = v;
    else if (o == VIRTIO_COMMON_GF) {
        d->driver &= ~(0xFFFFFFFFull << (32 * d->gfsel));
        d->driver |= (uint64_t)v << (32 * d->gfsel);
    }
}
static const struct virtio_common_ops DEV = { d_r8, d_r32, d_w8, d_w32 };

static int fails;
#define CHECK(x) do { if (!(x)) { printf("FAIL line %d: %s\n", __LINE__, #x); fails++; } } while (0)

int main(void) {
    struct cfg x;
    struct virtio_pci_caps caps;

    /* qemu-like layout: common, isr, device, notify chained from 0x34 */
    memset(&x, 0, sizeof x);
    x.b[VIRTIO_PCI_CFG_STATUS] = VIRTIO_PCI_STATUS_CAP_LIST;
    x.b[VIRTIO_PCI_CFG_CAP_PTR] = 0x84;
    cap(&x, 0x84, 0x70, 16, VIRTIO_PCI_CAP_COMMON_CFG, 4, 0x0000, 0x1000);
    cap(&x, 0x70, 0x60, 16, VIRTIO_PCI_CAP_ISR_CFG, 4, 0x1000, 0x1000);
    cap(&x, 0x60, 0xA0, 16, VIRTIO_PCI_CAP_DEVICE_CFG, 4, 0x2000, 0x1000);
    cap(&x, 0xA0, 0x40, 20, VIRTIO_PCI_CAP_NOTIFY_CFG, 4, 0x3000, 0x1000);
    put32(&x, 0xA0 + 16, 4);
    x.b[0x40] = 0x01; /* power management cap, ignored */
    x.b[0x41] = 0;
    CHECK(virtio_pci_caps_parse(&CFG, &x, &caps) == VIRTIO_OK);
    CHECK(caps.common.bar == 4 && caps.common.offset == 0 && caps.common.length == 0x1000);
    CHECK(caps.isr.offset == 0x1000 && caps.device.offset == 0x2000);
    CHECK(caps.notify.offset == 0x3000 && caps.notify_off_multiplier == 4);
    CHECK(virtio_pci_notify_offset(&caps, 3) == 0x300C);

    /* no capability list */
    x.b[VIRTIO_PCI_CFG_STATUS] = 0;
    CHECK(virtio_pci_caps_parse(&CFG, &x, &caps) == VIRTIO_ERR_NO_CAPS);
    x.b[VIRTIO_PCI_CFG_STATUS] = VIRTIO_PCI_STATUS_CAP_LIST;

    /* missing device cfg */
    x.b[0x60 + 3] = VIRTIO_PCI_CAP_PCI_CFG;
    CHECK(virtio_pci_caps_parse(&CFG, &x, &caps) == VIRTIO_ERR_MISSING_CAP);
    x.b[0x60 + 3] = VIRTIO_PCI_CAP_DEVICE_CFG;

    /* short capability */
    x.b[0x70 + 2] = 8;
    CHECK(virtio_pci_caps_parse(&CFG, &x, &caps) == VIRTIO_ERR_BAD_CAP);
    x.b[0x70 + 2] = 16;

    /* looping list terminates instead of hanging */
    x.b[0x40 + 1] = 0x84;
    x.b[0x40] = 0x01;
    CHECK(virtio_pci_caps_parse(&CFG, &x, &caps) == VIRTIO_OK);

    /* negotiation */
    {
        struct dev d = { .offered = VIRTIO_F_VERSION_1 | 0x5ull | (1ull << 40) };
        uint64_t acc = 0;
        CHECK(virtio_pci_negotiate(&DEV, &d, 0x1ull | (1ull << 40) | 0x8ull, &acc) == VIRTIO_OK);
        CHECK(acc == (VIRTIO_F_VERSION_1 | 0x1ull | (1ull << 40)));
        CHECK(d.driver == acc);
        CHECK(d.status == (VIRTIO_STATUS_ACK | VIRTIO_STATUS_DRIVER | VIRTIO_STATUS_FEATURES_OK));
    }
    {
        struct dev d = { .offered = 0x5ull }; /* legacy-only device */
        uint64_t acc = 0;
        CHECK(virtio_pci_negotiate(&DEV, &d, 0x1ull, &acc) == VIRTIO_ERR_NO_VERSION_1);
        CHECK((d.status & VIRTIO_STATUS_FAILED) != 0);
    }
    {
        struct dev d = { .offered = VIRTIO_F_VERSION_1, .reject_features = 1 };
        uint64_t acc = 0;
        CHECK(virtio_pci_negotiate(&DEV, &d, 0, &acc) == VIRTIO_ERR_FEATURES_REJECTED);
    }
    {
        struct dev d = { .status = 0x0F, .offered = VIRTIO_F_VERSION_1, .stuck_reset = 1 };
        uint64_t acc = 0;
        CHECK(virtio_pci_negotiate(&DEV, &d, 0, &acc) == VIRTIO_ERR_RESET);
    }

    if (fails) return 1;
    printf("virtio-pci: ok\n");
    return 0;
}
