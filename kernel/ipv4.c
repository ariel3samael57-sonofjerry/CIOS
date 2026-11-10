#include "include/ipv4.h"
#include "include/arp.h"
#include "include/net.h"
#include "include/netcfg.h"
#include "include/udp.h"
#include "include/tcp.h"
#include "include/arch_hal.h"
#include <stdint.h>


/* Implemented in udp.c */
int udp_handle(const uint8_t *ip, uint32_t iplen,
               uint32_t src_ip, uint32_t dst_ip);

static uint16_t ping_id = 1;
static uint16_t ping_seq;

uint16_t ip_checksum(const void *data, uint32_t len) {
    const uint8_t *p = (const uint8_t *)data;
    uint32_t sum = 0;
    for (uint32_t i = 0; i + 1 < len; i += 2)
        sum += ((uint16_t)p[i] << 8) | p[i + 1];
    if (len & 1)
        sum += (uint16_t)p[len - 1] << 8;
    while (sum >> 16)
        sum = (sum & 0xffff) + (sum >> 16);
    return (uint16_t)~sum;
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

void ipv4_init(void) {
    ping_id = 1;
    ping_seq = 0;
}

int ipv4_send(uint32_t dst_ip, uint8_t proto,
              const void *payload, uint32_t plen) {
    if (!net_present() || plen > 1400)
        return -1;

    uint8_t dst_mac[6];
    uint32_t self = netcfg_self();
    uint32_t mask = netcfg_mask();
    uint32_t gw   = netcfg_gw();

    /* Broadcast: no ARP */
    if (dst_ip == 0xFFFFFFFFu) {
        for (int i = 0; i < 6; i++) dst_mac[i] = 0xff;
    } else {
        uint32_t route = dst_ip;
        if ((dst_ip & mask) != (self & mask))
            route = gw;
        if (arp_resolve(route, dst_mac) < 0)
            return -1;
    }

    uint8_t src_mac[6];
    net_mac(src_mac);

    uint8_t frame[1514];
    /* Ethernet */
    for (int i = 0; i < 6; i++) frame[i] = dst_mac[i];
    for (int i = 0; i < 6; i++) frame[6 + i] = src_mac[i];
    frame[12] = 0x08; frame[13] = 0x00;

    uint8_t *ip = frame + 14;
    uint16_t total = (uint16_t)(20 + plen);
    ip[0] = 0x45;              /* v4, ihl=5 */
    ip[1] = 0;                 /* DSCP */
    ip[2] = (total >> 8) & 0xff;
    ip[3] = total & 0xff;
    ip[4] = 0; ip[5] = 0;      /* id */
    ip[6] = 0x40; ip[7] = 0;   /* DF */
    ip[8] = 64;                /* TTL */
    ip[9] = proto;
    ip[10] = 0; ip[11] = 0;    /* checksum later */
    ip[12] = (self >> 24) & 0xff;
    ip[13] = (self >> 16) & 0xff;
    ip[14] = (self >> 8) & 0xff;
    ip[15] = self & 0xff;
    ip[16] = (dst_ip >> 24) & 0xff;
    ip[17] = (dst_ip >> 16) & 0xff;
    ip[18] = (dst_ip >> 8) & 0xff;
    ip[19] = dst_ip & 0xff;
    uint16_t csum = ip_checksum(ip, 20);
    ip[10] = (csum >> 8) & 0xff;
    ip[11] = csum & 0xff;

    for (uint32_t i = 0; i < plen; i++)
        ip[20 + i] = ((const uint8_t *)payload)[i];

    uint32_t flen = 14 + 20 + plen;
    if (flen < 60) {
        for (uint32_t i = flen; i < 60; i++) frame[i] = 0;
        flen = 60;
    }
    return net_send(frame, flen);
}

/* ICMP echo reply handler — if echo request to us, reply */
static int icmp_handle(const uint8_t *ip, uint32_t iplen,
                       uint32_t src_ip, uint32_t dst_ip) {
    if (iplen < 20 + 8) return 0;
    const uint8_t *icmp = ip + 20;
    uint8_t type = icmp[0];
    uint8_t code = icmp[1];
    (void)code;
    if (type == 8 && dst_ip == netcfg_self()) {
        /* Echo request → reply */
        uint32_t icmplen = iplen - 20;
        uint8_t buf[1500];
        if (icmplen > sizeof(buf)) return 1;
        for (uint32_t i = 0; i < icmplen; i++)
            buf[i] = icmp[i];
        buf[0] = 0; /* echo reply */
        buf[2] = 0; buf[3] = 0;
        uint16_t cs = ip_checksum(buf, icmplen);
        buf[2] = (cs >> 8) & 0xff;
        buf[3] = cs & 0xff;
        ipv4_send(src_ip, IP_PROTO_ICMP, buf, icmplen);
        return 1;
    }
    if (type == 0) {
        /* Echo reply — reported by ping waiter */
        return 2;
    }
    return 0;
}

int ipv4_handle_frame(const uint8_t *frame, uint32_t len) {
    if (len < 14 + 20) return 0;
    uint16_t eth = ((uint16_t)frame[12] << 8) | frame[13];
    if (eth != ETH_P_IP) return 0;

    const uint8_t *ip = frame + 14;
    if ((ip[0] >> 4) != 4) return 0;
    uint32_t ihl = (ip[0] & 0xf) * 4;
    if (ihl < 20 || len < 14 + ihl) return 0;
    uint16_t total = ((uint16_t)ip[2] << 8) | ip[3];
    if (total < ihl || (uint32_t)(14 + total) > len)
        total = (uint16_t)(len - 14);

    uint32_t src = ((uint32_t)ip[12] << 24) | ((uint32_t)ip[13] << 16) |
                   ((uint32_t)ip[14] << 8) | ip[15];
    uint32_t dst = ((uint32_t)ip[16] << 24) | ((uint32_t)ip[17] << 16) |
                   ((uint32_t)ip[18] << 8) | ip[19];
    uint8_t proto = ip[9];

    if (proto == IP_PROTO_ICMP) {
        int r = icmp_handle(ip, total, src, dst);
        (void)r;
        return 1;
    }
    if (proto == IP_PROTO_UDP) {
        udp_handle(ip, total, src, dst);
    }
    if (proto == IP_PROTO_TCP) {
        tcp_handle(ip, total, src, dst);
        return 1;
    }
    return 1;
}

/* Poll RX, dispatch ARP + IPv4. Returns 1 if ICMP echo reply from expect_ip seen */
static int net_poll_once(uint32_t expect_ip, uint16_t expect_id, uint16_t expect_seq) {
    uint8_t buf[1600];
    int len = net_recv(buf, sizeof(buf));
    if (len <= 0) return 0;

    if (arp_handle_frame(buf, (uint32_t)len))
        return 0;

    if (len < 14 + 20) return 0;
    uint16_t eth = ((uint16_t)buf[12] << 8) | buf[13];
    if (eth != ETH_P_IP) return 0;

    const uint8_t *ip = buf + 14;
    uint32_t ihl = (ip[0] & 0xf) * 4;
    uint32_t src = ((uint32_t)ip[12] << 24) | ((uint32_t)ip[13] << 16) |
                   ((uint32_t)ip[14] << 8) | ip[15];
    uint8_t proto = ip[9];
    if (proto != IP_PROTO_ICMP) {
        ipv4_handle_frame(buf, (uint32_t)len);
        return 0;
    }
    const uint8_t *icmp = ip + ihl;
    if (icmp[0] != 0) { /* not echo reply */
        ipv4_handle_frame(buf, (uint32_t)len);
        return 0;
    }
    uint16_t id = ((uint16_t)icmp[4] << 8) | icmp[5];
    uint16_t seq = ((uint16_t)icmp[6] << 8) | icmp[7];
    if (src == expect_ip && id == expect_id && seq == expect_seq)
        return 1;
    return 0;
}

int icmp_ping(uint32_t dst_ip, int count) {
    if (!net_present()) {
        arch_write("ping: no net\n");
        return 0;
    }
    if (count < 1) count = 1;
    if (count > 10) count = 10;

    arch_write("PING ");
    arp_print_ip(dst_ip);
    arch_write(" from ");
    arp_print_ip(netcfg_self());
    arch_write("\n");

    uint16_t id = ping_id++;
    int replies = 0;

    for (int n = 0; n < count; n++) {
        uint16_t seq = ++ping_seq;
        uint8_t icmp[16];
        icmp[0] = 8; /* echo request */
        icmp[1] = 0;
        icmp[2] = 0; icmp[3] = 0;
        icmp[4] = (id >> 8) & 0xff;
        icmp[5] = id & 0xff;
        icmp[6] = (seq >> 8) & 0xff;
        icmp[7] = seq & 0xff;
        for (int i = 8; i < 16; i++)
            icmp[i] = (uint8_t)('A' + (i - 8));
        uint16_t cs = ip_checksum(icmp, 16);
        icmp[2] = (cs >> 8) & 0xff;
        icmp[3] = cs & 0xff;

        if (ipv4_send(dst_ip, IP_PROTO_ICMP, icmp, 16) < 0) {
            arch_write("  send failed\n");
            continue;
        }

        int got = 0;
        for (int wait = 0; wait < 40 && !got; wait++) {
            for (volatile int s = 0; s < 50000; s++)
                ;
            for (int k = 0; k < 8; k++) {
                if (net_poll_once(dst_ip, id, seq)) {
                    got = 1;
                    break;
                }
            }
        }
        if (got) {
            replies++;
            arch_write("  reply from ");
            arp_print_ip(dst_ip);
            arch_write(" seq=");
            dec(seq);
            arch_write("\n");
        } else {
            arch_write("  timeout seq=");
            dec(seq);
            arch_write("\n");
        }
    }
    arch_write("ping: ");
    dec((uint64_t)replies);
    arch_write("/");
    dec((uint64_t)count);
    arch_write(" replies\n");
    return replies;
}
