/* Host test for kernel/virtio_pci.c (job #2502) against a fake PCI config
 * space and a fake MMIO BAR. */
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include "../kernel/include/virtio_pci.h"

static uint8_t cfg[256];
static uint8_t bar_mem[0x4000] __attribute__((aligned(4096)));

uint32_t pci_cfg_read32(uint8_t b, uint8_t d, uint8_t f, uint8_t o) {
    (void)b; (void)d; (void)f; uint32_t v; memcpy(&v, cfg + o, 4); return v; }
uint16_t pci_cfg_read16(uint8_t b, uint8_t d, uint8_t f, uint8_t o) {
    (void)b; (void)d; (void)f; uint16_t v; memcpy(&v, cfg + o, 2); return v; }
uint8_t pci_cfg_read8(uint8_t b, uint8_t d, uint8_t f, uint8_t o) {
    (void)b; (void)d; (void)f; return cfg[o]; }

static void w8(int o, uint8_t v) { cfg[o] = v; }
static void w32(int o, uint32_t v) { memcpy(cfg + o, &v, 4); }

/* vendor cap at `at`: type, bar, offset, length, next */
static void vcap(int at, uint8_t next, uint8_t type, uint8_t bar, uint32_t off, uint32_t len) {
    w8(at, 0x09); w8(at + 1, next); w8(at + 2, type == 2 ? 20 : 16);
    w8(at + 3, type); w8(at + 4, bar); w32(at + 8, off); w32(at + 12, len);
}

static void setup_modern(void) {
    memset(cfg, 0, sizeof cfg);
    memset(bar_mem, 0, sizeof bar_mem);
    uint64_t base = (uint64_t)(uintptr_t)bar_mem;
    w32(0x10 + 4 * 4, (uint32_t)(base & 0xFFFFFFF0u) | 0x4);   /* BAR4: 64-bit mem */
    w32(0x10 + 5 * 4, (uint32_t)(base >> 32));
    w32(0x10 + 0 * 4, 0xC001);                                 /* BAR0: I/O */
    cfg[0x06] = 0x10;                                          /* cap list */
    cfg[0x34] = 0x40;
    w8(0x40, 0x11); w8(0x41, 0x50);                            /* MSI-X cap, skipped */
    vcap(0x50, 0x60, 1, 4, 0x0000, 0x38);                      /* common */
    vcap(0x60, 0x74, 2, 4, 0x3000, 0x1000); w32(0x60 + 16, 4); /* notify, mult 4 */
    vcap(0x74, 0x84, 3, 4, 0x1000, 0x1);                       /* isr */
    vcap(0x84, 0x94, 4, 4, 0x2000, 0x40);                      /* device cfg */
    vcap(0x94, 0xA4, 1, 4, 0x0800, 0x38);                      /* 2nd common: ignored */
    vcap(0xA4, 0x00, 5, 0, 0, 0);                              /* PCI_CFG cap: skipped */
}

static int fails;
#define CHECK(c, m) do { if (!(c)) { fprintf(stderr, "FAIL: %s\n", m); fails++; } } while (0)

int main(void) {
    struct virtio_pci_dev d;
    _Static_assert(sizeof(struct virtio_pci_common_cfg) == 0x38, "common cfg layout");

    setup_modern();
    CHECK(virtio_pci_bar_base(0, 3, 0, 4) == (uint64_t)(uintptr_t)bar_mem, "64-bit BAR base");
    CHECK(virtio_pci_bar_base(0, 3, 0, 0) == 0, "I/O BAR -> 0");
    CHECK(virtio_pci_find_caps(&d, 0, 3, 0) == 0, "find caps ok");
    CHECK((void *)d.common == (void *)bar_mem, "common = first common cap (BAR4+0)");
    CHECK((void *)d.isr == (void *)(bar_mem + 0x1000), "isr addr");
    CHECK((void *)d.device_cfg == (void *)(bar_mem + 0x2000) && d.device_cfg_len == 0x40, "device cfg");
    CHECK((void *)d.notify_base == (void *)(bar_mem + 0x3000) && d.notify_off_multiplier == 4, "notify");
    CHECK(d.caps_found == ((1u << 1) | (1u << 2) | (1u << 3) | (1u << 4)), "caps mask");
    CHECK((void *)virtio_pci_notify_addr(&d, 3) == (void *)(bar_mem + 0x3000 + 12), "notify addr q3");

    /* negotiation: device offers bits 0,5 in both words -> VERSION_1 (32) offered */
    d.common->device_feature = 0x21;
    CHECK(virtio_pci_negotiate(&d, (1ull << 5) | (1ull << 7)) == 0, "negotiate ok");
    CHECK(d.features == ((1ull << 5) | (1ull << 32)), "accepted = (wanted|V1) & offered");
    CHECK(d.common->device_status == (VIRTIO_STATUS_ACK | VIRTIO_STATUS_DRIVER | VIRTIO_STATUS_FEATURES_OK),
          "status ACK|DRIVER|FEATURES_OK");
    CHECK(d.common->driver_feature_select == 1 && d.common->driver_feature == 1, "high word written last");
    CHECK(d.common->device_feature_select == 1, "device feature select sequence");

    /* no VERSION_1 offered -> refuse and set FAILED */
    d.common->device_feature = 0x20;
    CHECK(virtio_pci_negotiate(&d, 1ull << 5) == VIRTIO_PCI_ENOVERSION1, "legacy-only features refused");
    CHECK(d.common->device_status & VIRTIO_STATUS_FAILED, "FAILED set");

    /* no cap list */
    setup_modern(); cfg[0x06] = 0;
    CHECK(virtio_pci_find_caps(&d, 0, 3, 0) == VIRTIO_PCI_ENOCAPLIST, "no cap list");
    /* legacy device: only the MSI-X cap */
    setup_modern(); w8(0x41, 0x00);
    CHECK(virtio_pci_find_caps(&d, 0, 3, 0) == VIRTIO_PCI_ENOCOMMON, "legacy -> no common");
    /* cap pointing at the I/O BAR */
    setup_modern(); w8(0x50 + 4, 0);
    CHECK(virtio_pci_find_caps(&d, 0, 3, 0) == VIRTIO_PCI_EBAR, "common on I/O BAR refused");
    /* common cap too short */
    setup_modern(); w32(0x50 + 12, 0x10);
    CHECK(virtio_pci_find_caps(&d, 0, 3, 0) == VIRTIO_PCI_EBAR, "short common cap refused");
    /* self-looping list terminates */
    setup_modern(); w8(0x51, 0x50);
    CHECK(virtio_pci_find_caps(&d, 0, 3, 0) == 0 && d.caps_found == (1u << 1), "self-loop terminates");
    /* negotiate without caps */
    struct virtio_pci_dev empty = {0};
    CHECK(virtio_pci_negotiate(&empty, 0) == VIRTIO_PCI_ENOCOMMON, "negotiate w/o common");

    if (fails) { fprintf(stderr, "%d failure(s)\n", fails); return 1; }
    puts("virtio pci transport: ok");
    return 0;
}
