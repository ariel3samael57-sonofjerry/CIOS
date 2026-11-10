#include "include/arp.h"
#include "include/net.h"
#include "include/arch_hal.h"
#include <stdint.h>

#define ARP_CACHE_MAX 16
#define ETH_P_ARP 0x0806
#define ARP_OP_REQUEST 1
#define ARP_OP_REPLY   2

static struct arp_entry cache[ARP_CACHE_MAX];
static uint8_t self_mac[6];
static uint32_t self_ip = NET_IP_SELF;


void arp_set_self_ip(uint32_t ip) { self_ip = ip; }
uint32_t arp_self_ip(void) { return self_ip; }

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

static void hex2(uint8_t b) {
    const char *h = "0123456789abcdef";
    char c[3] = { h[b >> 4], h[b & 0xf], 0 };
    arch_write(c);
}

void arp_print_ip(uint32_t ip) {
    dec((ip >> 24) & 0xff); arch_write(".");
    dec((ip >> 16) & 0xff); arch_write(".");
    dec((ip >> 8) & 0xff); arch_write(".");
    dec(ip & 0xff);
}

static void print_mac(const uint8_t *m) {
    for (int i = 0; i < 6; i++) {
        hex2(m[i]);
        if (i < 5) arch_write(":");
    }
}

static void cache_put(uint32_t ip, const uint8_t *mac) {
    for (int i = 0; i < ARP_CACHE_MAX; i++) {
        if (cache[i].valid && cache[i].ip == ip) {
            for (int j = 0; j < 6; j++) cache[i].mac[j] = mac[j];
            return;
        }
    }
    for (int i = 0; i < ARP_CACHE_MAX; i++) {
        if (!cache[i].valid) {
            cache[i].valid = 1;
            cache[i].ip = ip;
            for (int j = 0; j < 6; j++) cache[i].mac[j] = mac[j];
            return;
        }
    }
    /* overwrite slot 0 */
    cache[0].valid = 1;
    cache[0].ip = ip;
    for (int j = 0; j < 6; j++) cache[0].mac[j] = mac[j];
}

int arp_cache_lookup(uint32_t ip, uint8_t mac[6]) {
    for (int i = 0; i < ARP_CACHE_MAX; i++) {
        if (cache[i].valid && cache[i].ip == ip) {
            for (int j = 0; j < 6; j++) mac[j] = cache[i].mac[j];
            return 0;
        }
    }
    return -1;
}

void arp_cache_show(void) {
    arch_write("ARP cache:\n");
    int any = 0;
    for (int i = 0; i < ARP_CACHE_MAX; i++) {
        if (!cache[i].valid) continue;
        any = 1;
        arch_write("  ");
        arp_print_ip(cache[i].ip);
        arch_write(" -> ");
        print_mac(cache[i].mac);
        arch_write("\n");
    }
    if (!any) arch_write("  (empty)\n");
}

void arp_init(void) {
    for (int i = 0; i < ARP_CACHE_MAX; i++)
        cache[i].valid = 0;
    if (net_present())
        net_mac(self_mac);
    else {
        self_mac[0] = 0x02; self_mac[1] = 0x00; self_mac[2] = 0x00;
        self_mac[3] = 0x41; self_mac[4] = 0x49; self_mac[5] = 0x53;
    }
    /* QEMU -netdev user SLIRP well-known gateway MAC (10.0.2.2) */
    {
        uint8_t gw_mac[6] = { 0x52, 0x55, 0x0a, 0x00, 0x02, 0x02 };
        cache_put(NET_IP_GW, gw_mac);
        arch_write("ARP: seeded QEMU gw 10.0.2.2\n");
    }
}

int arp_handle_frame(const uint8_t *frame, uint32_t len) {
    if (len < 42) return 0;
    uint16_t ethertype = ((uint16_t)frame[12] << 8) | frame[13];
    if (ethertype != ETH_P_ARP) return 0;

    const uint8_t *a = frame + 14;
    uint16_t htype = ((uint16_t)a[0] << 8) | a[1];
    uint16_t ptype = ((uint16_t)a[2] << 8) | a[3];
    uint8_t hlen = a[4], plen = a[5];
    uint16_t op = ((uint16_t)a[6] << 8) | a[7];
    if (htype != 1 || ptype != 0x0800 || hlen != 6 || plen != 4)
        return 1;

    const uint8_t *sha = a + 8;           /* sender MAC */
    uint32_t spa = ((uint32_t)a[14] << 24) | ((uint32_t)a[15] << 16) |
                   ((uint32_t)a[16] << 8) | a[17];
    /* tha = a+18, tpa = a+24 */
    uint32_t tpa = ((uint32_t)a[24] << 24) | ((uint32_t)a[25] << 16) |
                   ((uint32_t)a[26] << 8) | a[27];

    if (op == ARP_OP_REPLY || op == ARP_OP_REQUEST) {
        cache_put(spa, sha);
        if (op == ARP_OP_REPLY) {
            arch_write("ARP: reply ");
            arp_print_ip(spa);
            arch_write(" is at ");
            print_mac(sha);
            arch_write("\n");
        } else if (tpa == self_ip) {
            /* Someone asking for us — optional reply later */
            arch_write("ARP: request for us from ");
            arp_print_ip(spa);
            arch_write("\n");
        }
    }
    return 1;
}

int arp_request(uint32_t ip) {
    if (!net_present()) return -1;
    net_mac(self_mac);

    uint8_t frame[60];
    /* Ethernet: broadcast */
    for (int i = 0; i < 6; i++) frame[i] = 0xff;
    for (int i = 0; i < 6; i++) frame[6 + i] = self_mac[i];
    frame[12] = 0x08; frame[13] = 0x06;

    uint8_t *a = frame + 14;
    a[0] = 0x00; a[1] = 0x01; /* htype ethernet */
    a[2] = 0x08; a[3] = 0x00; /* ptype IPv4 */
    a[4] = 6; a[5] = 4;
    a[6] = 0x00; a[7] = ARP_OP_REQUEST;
    for (int i = 0; i < 6; i++) a[8 + i] = self_mac[i];
    a[14] = (self_ip >> 24) & 0xff;
    a[15] = (self_ip >> 16) & 0xff;
    a[16] = (self_ip >> 8) & 0xff;
    a[17] = self_ip & 0xff;
    for (int i = 0; i < 6; i++) a[18 + i] = 0x00; /* tha unknown */
    a[24] = (ip >> 24) & 0xff;
    a[25] = (ip >> 16) & 0xff;
    a[26] = (ip >> 8) & 0xff;
    a[27] = ip & 0xff;
    for (int i = 42; i < 60; i++) frame[i] = 0;

    arch_write("ARP: who-has ");
    arp_print_ip(ip);
    arch_write(" tell ");
    arp_print_ip(self_ip);
    arch_write("\n");
    return net_send(frame, 60);
}

int arp_resolve(uint32_t ip, uint8_t mac[6]) {
    if (arp_cache_lookup(ip, mac) == 0)
        return 0;

    if (arp_request(ip) < 0)
        return -1;

    /* Poll RX for replies */
    uint8_t buf[1600];
    for (int attempt = 0; attempt < 40; attempt++) {
        /* ~yield; drain more aggressively */
        for (volatile int s = 0; s < 200000; s++)
            ;
        for (int n = 0; n < 32; n++) {
            int len = net_recv(buf, sizeof(buf));
            if (len <= 0) break;
            arp_handle_frame(buf, (uint32_t)len);
        }
        if (arp_cache_lookup(ip, mac) == 0)
            return 0;
        if ((attempt & 3) == 3)
            arp_request(ip);
    }
    arch_write("ARP: timeout resolving ");
    arp_print_ip(ip);
    arch_write("\n");
    return -1;
}
