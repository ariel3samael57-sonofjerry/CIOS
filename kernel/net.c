#include "include/net.h"
#include "include/arch_hal.h"
#include <stdint.h>

/* MMIO driver (aarch64/riscv64) */
int virtio_net_init(void);
int virtio_net_send(const void *frame, uint32_t len);
int virtio_net_ready(void);
void virtio_net_mac(uint8_t out[6]);
uint64_t virtio_net_tx_count(void);
uint64_t virtio_net_rx_count(void);
int virtio_net_poll(void *out, uint32_t max);
int virtio_net_drain(int max_pkts);
uint32_t virtio_net_last_rx_len(void);
const uint8_t *virtio_net_last_rx(void);

/* PCI legacy driver (x86) */
int virtio_net_pci_init(void);
int virtio_net_pci_ready(void);
void virtio_net_pci_mac(uint8_t out[6]);
int virtio_net_pci_send(const void *frame, uint32_t len);
int virtio_net_pci_poll(void *out, uint32_t max);
int virtio_net_pci_drain(int max_pkts);
uint64_t virtio_net_pci_tx_count(void);
uint64_t virtio_net_pci_rx_count(void);
uint32_t virtio_net_pci_last_rx_len(void);
const uint8_t *virtio_net_pci_last_rx(void);

static int use_pci;

int net_init(void) {
    use_pci = 0;
    if (virtio_net_pci_init() == 0) {
        use_pci = 1;
        return 0;
    }
    return virtio_net_init();
}

int net_present(void) {
    return use_pci ? virtio_net_pci_ready() : virtio_net_ready();
}

void net_mac(uint8_t out[6]) {
    if (use_pci) virtio_net_pci_mac(out);
    else virtio_net_mac(out);
}

static void hex2(uint8_t b) {
    const char *h = "0123456789abcdef";
    char c[3] = { h[b >> 4], h[b & 0xf], 0 };
    arch_write(c);
}

static void dec(uint64_t v) {
    char buf[24];
    int i = 0;
    if (!v) { arch_write("0"); return; }
    while (v) { buf[i++] = '0' + (v % 10); v /= 10; }
    while (i--) {
        char c[2] = { buf[i], 0 };
        arch_write(c);
    }
}

void net_report(void) {
    if (!net_present()) {
        arch_write("net: no virtio-net\n");
        return;
    }
    uint8_t m[6];
    net_mac(m);
    arch_write(use_pci ? "net: virtio-net-pci mac=" : "net: virtio-net mac=");
    for (int i = 0; i < 6; i++) {
        hex2(m[i]);
        if (i < 5) arch_write(":");
    }
    arch_write(" tx=");
    dec(use_pci ? virtio_net_pci_tx_count() : virtio_net_tx_count());
    arch_write(" rx=");
    dec(use_pci ? virtio_net_pci_rx_count() : virtio_net_rx_count());
    arch_write("\n");
}

int net_send(const void *frame, uint32_t len) {
    return use_pci ? virtio_net_pci_send(frame, len) : virtio_net_send(frame, len);
}

int net_recv(void *buf, uint32_t max) {
    return use_pci ? virtio_net_pci_poll(buf, max) : virtio_net_poll(buf, max);
}

int net_drain(int n) {
    return use_pci ? virtio_net_pci_drain(n) : virtio_net_drain(n);
}

int net_send_test(void) {
    if (!net_present()) return -1;
    uint8_t m[6];
    net_mac(m);
    uint8_t frame[64];
    for (int i = 0; i < 6; i++) frame[i] = 0xff;
    for (int i = 0; i < 6; i++) frame[6 + i] = m[i];
    frame[12] = 0x88; frame[13] = 0xB5;
    frame[14] = 'A'; frame[15] = 'I'; frame[16] = 'O'; frame[17] = 'S';
    for (int i = 18; i < 60; i++) frame[i] = 0;
    return net_send(frame, 60);
}

int net_rx_test(void) {
    if (!net_present()) return -1;
    net_send_test();
    for (volatile int i = 0; i < 200000; i++)
        ;
    int n = net_drain(16);
    arch_write("net: rx_test drained ");
    dec((uint64_t)n);
    arch_write(" pkt(s)\n");
    return n;
}


/* M4: drain RX and demux ARP (call from wait loops) */
int net_poll_stack(int max_pkts) {
    extern void arp_handle_frame(const uint8_t *frame, uint32_t len);
    uint8_t buf[1600];
    int n = 0;
    for (int i = 0; i < max_pkts; i++) {
        int len = net_recv(buf, sizeof(buf));
        if (len <= 0) break;
        if (len >= 14) {
            uint16_t eth = ((uint16_t)buf[12] << 8) | buf[13];
            if (eth == 0x0806)
                arp_handle_frame(buf, (uint32_t)len);
        }
        n++;
    }
    return n;
}
