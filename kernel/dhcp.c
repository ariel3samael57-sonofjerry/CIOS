#include "include/dhcp.h"
#include "include/netcfg.h"
#include "include/udp.h"
#include "include/ipv4.h"
#include "include/arp.h"
#include "include/net.h"
#include "include/arch_hal.h"
#include <stdint.h>

extern void net_mac(uint8_t out[6]);
extern uint16_t ip_checksum(const void *data, uint32_t len);

/* BOOTP/DHCP fixed header (236 bytes) + magic + options */
#define DHCP_MIN 240
#define DHCP_OPT_END 255
#define DHCP_OPT_PAD 0
#define DHCP_OPT_SUBNET 1
#define DHCP_OPT_ROUTER 3
#define DHCP_OPT_DNS 6
#define DHCP_OPT_REQ_IP 50
#define DHCP_OPT_LEASE 51
#define DHCP_OPT_MSGTYPE 53
#define DHCP_OPT_SERVER_ID 54
#define DHCP_OPT_PARAM_REQ 55
#define DHCP_OPT_HOSTNAME 12

#define DHCP_DISCOVER 1
#define DHCP_OFFER    2
#define DHCP_REQUEST  3
#define DHCP_ACK      5
#define DHCP_NAK      6

#define DHCP_MAGIC 0x63825363u

static uint32_t dhcp_xid;
static uint32_t lease_secs;
static int      have_lease;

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

void dhcp_init(void) {
    dhcp_xid = 0x41494F53; /* 'CIOS' */
    lease_secs = 0;
    have_lease = 0;
}

/* Build ethernet + IPv4 + UDP + BOOTP for broadcast DHCP (src IP 0.0.0.0). */
static int dhcp_tx_broadcast(const uint8_t *bootp, uint32_t blen) {
    if (!net_present() || blen > 1400)
        return -1;

    uint8_t src_mac[6];
    net_mac(src_mac);

    uint8_t frame[1514];
    /* Ethernet broadcast */
    for (int i = 0; i < 6; i++) frame[i] = 0xff;
    for (int i = 0; i < 6; i++) frame[6 + i] = src_mac[i];
    frame[12] = 0x08; frame[13] = 0x00;

    uint8_t *ip = frame + 14;
    uint16_t ulen = (uint16_t)(8 + blen);
    uint16_t total = (uint16_t)(20 + ulen);

    ip[0] = 0x45;
    ip[1] = 0;
    ip[2] = (total >> 8) & 0xff;
    ip[3] = total & 0xff;
    ip[4] = 0; ip[5] = 0;
    ip[6] = 0x00; ip[7] = 0;   /* allow fragments; not DF for DHCP */
    ip[8] = 64;
    ip[9] = IP_PROTO_UDP;
    ip[10] = 0; ip[11] = 0;
    /* src 0.0.0.0 */
    ip[12] = 0; ip[13] = 0; ip[14] = 0; ip[15] = 0;
    /* dst 255.255.255.255 */
    ip[16] = 255; ip[17] = 255; ip[18] = 255; ip[19] = 255;
    uint16_t csum = ip_checksum(ip, 20);
    ip[10] = (csum >> 8) & 0xff;
    ip[11] = csum & 0xff;

    uint8_t *udp = ip + 20;
    udp[0] = (DHCP_CLIENT_PORT >> 8) & 0xff;
    udp[1] = DHCP_CLIENT_PORT & 0xff;
    udp[2] = (DHCP_SERVER_PORT >> 8) & 0xff;
    udp[3] = DHCP_SERVER_PORT & 0xff;
    udp[4] = (ulen >> 8) & 0xff;
    udp[5] = ulen & 0xff;
    udp[6] = 0; udp[7] = 0; /* checksum optional */

    for (uint32_t i = 0; i < blen; i++)
        udp[8 + i] = bootp[i];

    uint32_t flen = 14 + 20 + ulen;
    if (flen < 60) {
        for (uint32_t i = flen; i < 60; i++) frame[i] = 0;
        flen = 60;
    }
    return net_send(frame, flen);
}

static void bootp_clear(uint8_t *b, uint32_t n) {
    for (uint32_t i = 0; i < n; i++) b[i] = 0;
}

static uint32_t bootp_build_discover(uint8_t *b, uint32_t max, uint32_t xid) {
    if (max < 300) return 0;
    bootp_clear(b, max);
    b[0] = 1;   /* BOOTREQUEST */
    b[1] = 1;   /* ethernet */
    b[2] = 6;   /* hw addr len */
    b[3] = 0;   /* hops */
    b[4] = (xid >> 24) & 0xff;
    b[5] = (xid >> 16) & 0xff;
    b[6] = (xid >> 8) & 0xff;
    b[7] = xid & 0xff;
    /* secs, flags (broadcast) */
    b[8] = 0; b[9] = 0;
    b[10] = 0x80; b[11] = 0x00; /* broadcast flag */
    /* ciaddr, yiaddr, siaddr, giaddr = 0 */
    uint8_t mac[6];
    net_mac(mac);
    for (int i = 0; i < 6; i++) b[28 + i] = mac[i];

    /* magic cookie */
    b[236] = 0x63; b[237] = 0x82; b[238] = 0x53; b[239] = 0x63;

    uint32_t o = 240;
    /* option 53: message type = DISCOVER */
    b[o++] = DHCP_OPT_MSGTYPE; b[o++] = 1; b[o++] = DHCP_DISCOVER;
    /* option 55: parameter request list */
    b[o++] = DHCP_OPT_PARAM_REQ; b[o++] = 4;
    b[o++] = DHCP_OPT_SUBNET;
    b[o++] = DHCP_OPT_ROUTER;
    b[o++] = DHCP_OPT_DNS;
    b[o++] = DHCP_OPT_LEASE;
    /* option 12: hostname */
    b[o++] = DHCP_OPT_HOSTNAME; b[o++] = 4;
    b[o++] = 'C'; b[o++] = 'I'; b[o++] = 'O'; b[o++] = 'S';
    b[o++] = DHCP_OPT_END;
    return o;
}

static uint32_t bootp_build_request(uint8_t *b, uint32_t max, uint32_t xid,
                                    uint32_t req_ip, uint32_t server_id) {
    if (max < 300) return 0;
    bootp_clear(b, max);
    b[0] = 1;
    b[1] = 1;
    b[2] = 6;
    b[3] = 0;
    b[4] = (xid >> 24) & 0xff;
    b[5] = (xid >> 16) & 0xff;
    b[6] = (xid >> 8) & 0xff;
    b[7] = xid & 0xff;
    b[10] = 0x80; b[11] = 0x00;
    uint8_t mac[6];
    net_mac(mac);
    for (int i = 0; i < 6; i++) b[28 + i] = mac[i];

    b[236] = 0x63; b[237] = 0x82; b[238] = 0x53; b[239] = 0x63;

    uint32_t o = 240;
    b[o++] = DHCP_OPT_MSGTYPE; b[o++] = 1; b[o++] = DHCP_REQUEST;
    b[o++] = DHCP_OPT_REQ_IP; b[o++] = 4;
    b[o++] = (req_ip >> 24) & 0xff;
    b[o++] = (req_ip >> 16) & 0xff;
    b[o++] = (req_ip >> 8) & 0xff;
    b[o++] = req_ip & 0xff;
    b[o++] = DHCP_OPT_SERVER_ID; b[o++] = 4;
    b[o++] = (server_id >> 24) & 0xff;
    b[o++] = (server_id >> 16) & 0xff;
    b[o++] = (server_id >> 8) & 0xff;
    b[o++] = server_id & 0xff;
    b[o++] = DHCP_OPT_PARAM_REQ; b[o++] = 4;
    b[o++] = DHCP_OPT_SUBNET;
    b[o++] = DHCP_OPT_ROUTER;
    b[o++] = DHCP_OPT_DNS;
    b[o++] = DHCP_OPT_LEASE;
    b[o++] = DHCP_OPT_END;
    return o;
}

/* Parse BOOTP payload; fill offered fields. Returns message type or 0. */
int dhcp_parse_pkt(const uint8_t *b, uint32_t len, uint32_t expected_xid,
                   uint32_t *yiaddr, uint32_t *server_id,
                   uint32_t *mask, uint32_t *gw, uint32_t *dns,
                   uint32_t *lease) {
    if (len < DHCP_MIN) return 0;
    if (b[0] != 2) return 0; /* BOOTREPLY */
    uint32_t xid = ((uint32_t)b[4] << 24) | ((uint32_t)b[5] << 16) |
                   ((uint32_t)b[6] << 8) | b[7];
    if (expected_xid && xid != expected_xid) return 0;

    *yiaddr = ((uint32_t)b[16] << 24) | ((uint32_t)b[17] << 16) |
              ((uint32_t)b[18] << 8) | b[19];

    if (b[236] != 0x63 || b[237] != 0x82 || b[238] != 0x53 || b[239] != 0x63)
        return 0;

    int msgtype = 0;
    *server_id = 0;
    *mask = 0;
    *gw = 0;
    *dns = 0;
    *lease = 0;

    uint32_t o = 240;
    while (o < len) {
        uint8_t code = b[o++];
        if (code == DHCP_OPT_END) break;
        if (code == DHCP_OPT_PAD) continue;
        if (o >= len) break;
        uint8_t olen = b[o++];
        if (o + olen > len) break;
        const uint8_t *v = b + o;
        switch (code) {
        case DHCP_OPT_MSGTYPE:
            if (olen >= 1) msgtype = v[0];
            break;
        case DHCP_OPT_SERVER_ID:
            if (olen >= 4)
                *server_id = ((uint32_t)v[0] << 24) | ((uint32_t)v[1] << 16) |
                             ((uint32_t)v[2] << 8) | v[3];
            break;
        case DHCP_OPT_SUBNET:
            if (olen >= 4)
                *mask = ((uint32_t)v[0] << 24) | ((uint32_t)v[1] << 16) |
                        ((uint32_t)v[2] << 8) | v[3];
            break;
        case DHCP_OPT_ROUTER:
            if (olen >= 4)
                *gw = ((uint32_t)v[0] << 24) | ((uint32_t)v[1] << 16) |
                      ((uint32_t)v[2] << 8) | v[3];
            break;
        case DHCP_OPT_DNS:
            if (olen >= 4)
                *dns = ((uint32_t)v[0] << 24) | ((uint32_t)v[1] << 16) |
                       ((uint32_t)v[2] << 8) | v[3];
            break;
        case DHCP_OPT_LEASE:
            if (olen >= 4)
                *lease = ((uint32_t)v[0] << 24) | ((uint32_t)v[1] << 16) |
                         ((uint32_t)v[2] << 8) | v[3];
            break;
        default:
            break;
        }
        o += olen;
    }
    return msgtype;
}

/* Poll for one DHCP reply matching xid; returns msgtype or 0 */
static int dhcp_wait_reply(uint32_t *yiaddr, uint32_t *server_id,
                           uint32_t *mask, uint32_t *gw, uint32_t *dns,
                           uint32_t *lease, int attempts) {
    uint8_t payload[1500];
    for (int a = 0; a < attempts; a++) {
        for (volatile int s = 0; s < 200000; s++)
            ;
        /* Drain + ARP demux so replies aren't stuck in virtqueue */
        extern int net_poll_stack(int max_pkts);
        net_poll_stack(16);
        uint32_t src_ip = 0;
        uint16_t src_port = 0;
        int n = udp_recv(DHCP_CLIENT_PORT, &src_ip, &src_port,
                         payload, sizeof(payload));
        if (n <= 0)
            continue;
        (void)src_ip;
        (void)src_port;
        int mt = dhcp_parse_pkt(payload, (uint32_t)n, dhcp_xid, yiaddr,
                                server_id, mask, gw, dns, lease);
        if (mt)
            return mt;
    }
    return 0;
}

int dhcp_discover(void) {
    if (!net_present()) {
        arch_write("dhcp: no net\n");
        return -1;
    }

    dhcp_xid++;
    have_lease = 0;
    lease_secs = 0;

    uint8_t bootp[400];
    uint32_t blen = bootp_build_discover(bootp, sizeof(bootp), dhcp_xid);
    if (!blen) {
        arch_write("dhcp: build DISCOVER failed\n");
        return -1;
    }

    arch_write("dhcp: DISCOVER xid=");
    dec(dhcp_xid);
    arch_write("\n");

    if (dhcp_tx_broadcast(bootp, blen) < 0) {
        arch_write("dhcp: TX DISCOVER failed\n");
        return -1;
    }

    uint32_t yi = 0, sid = 0, mask = 0, gw = 0, dns = 0, lease = 0;
    int mt = dhcp_wait_reply(&yi, &sid, &mask, &gw, &dns, &lease, 80);
    if (mt != DHCP_OFFER || yi == 0) {
        arch_write("dhcp: no OFFER\n");
        return -1;
    }

    arch_write("dhcp: OFFER ");
    arp_print_ip(yi);
    arch_write(" from ");
    arp_print_ip(sid);
    arch_write("\n");

    /* REQUEST */
    blen = bootp_build_request(bootp, sizeof(bootp), dhcp_xid, yi, sid);
    if (!blen) {
        arch_write("dhcp: build REQUEST failed\n");
        return -1;
    }
    arch_write("dhcp: REQUEST ");
    arp_print_ip(yi);
    arch_write("\n");
    if (dhcp_tx_broadcast(bootp, blen) < 0) {
        arch_write("dhcp: TX REQUEST failed\n");
        return -1;
    }

    yi = 0; sid = 0; mask = 0; gw = 0; dns = 0; lease = 0;
    mt = dhcp_wait_reply(&yi, &sid, &mask, &gw, &dns, &lease, 80);
    if (mt == DHCP_NAK) {
        arch_write("dhcp: NAK\n");
        return -1;
    }
    if (mt != DHCP_ACK || yi == 0) {
        arch_write("dhcp: no ACK\n");
        return -1;
    }

    if (!mask) mask = NET_IP_MASK;
    if (!gw)   gw   = NET_IP_GW;
    if (!dns)  dns  = 0x0A000203;

    netcfg_set(yi, mask, gw, dns);
    /* Keep ARP self_ip in sync */
    extern void arp_set_self_ip(uint32_t ip);
    arp_set_self_ip(yi);

    lease_secs = lease;
    have_lease = 1;

    arch_write("dhcp: ACK ");
    arp_print_ip(yi);
    arch_write(" lease=");
    dec(lease);
    arch_write("s\n");
    netcfg_report();
    return 0;
}

void dhcp_report(void) {
    if (!have_lease) {
        arch_write("dhcp: no lease (using defaults)\n");
        netcfg_report();
        return;
    }
    arch_write("dhcp: lease active, secs=");
    dec(lease_secs);
    arch_write("\n");
    netcfg_report();
}
