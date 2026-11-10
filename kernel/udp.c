#include "include/udp.h"
#include "include/ipv4.h"
#include "include/arp.h"
#include "include/net.h"
#include "include/netcfg.h"
#include "include/arch_hal.h"
#include <stdint.h>


/* Simple one-shot RX filter state for udp_recv */
static uint16_t  rx_want_port;
static int       rx_have;
static uint32_t  rx_src_ip;
static uint16_t  rx_src_port;
static uint8_t   rx_payload[1400];
static uint32_t  rx_plen;

void udp_init(void) {
    rx_have = 0;
    rx_want_port = 0;
    rx_plen = 0;
}

/* Called from ipv4_handle_frame when proto == UDP */
int udp_handle(const uint8_t *ip, uint32_t iplen,
               uint32_t src_ip, uint32_t dst_ip) {
    (void)dst_ip;
    if (iplen < 20 + 8) return 0;
    uint32_t ihl = (ip[0] & 0xf) * 4;
    if (ihl < 20 || iplen < ihl + 8) return 0;

    const uint8_t *udp = ip + ihl;
    uint16_t sport = ((uint16_t)udp[0] << 8) | udp[1];
    uint16_t dport = ((uint16_t)udp[2] << 8) | udp[3];
    uint16_t ulen  = ((uint16_t)udp[4] << 8) | udp[5];
    if (ulen < 8) return 0;
    uint32_t plen = ulen - 8;
    if (ihl + 8 + plen > iplen)
        plen = iplen - ihl - 8;

    if (rx_want_port && dport == rx_want_port && !rx_have) {
        if (plen > sizeof(rx_payload))
            plen = sizeof(rx_payload);
        for (uint32_t i = 0; i < plen; i++)
            rx_payload[i] = udp[8 + i];
        rx_plen = plen;
        rx_src_ip = src_ip;
        rx_src_port = sport;
        rx_have = 1;
        return 1;
    }
    return 0;
}

int udp_send(uint16_t src_port, uint32_t dst_ip, uint16_t dst_port,
             const void *payload, uint32_t plen) {
    if (!net_present() || plen > 1400)
        return -1;

    uint8_t buf[8 + 1400];
    uint16_t ulen = (uint16_t)(8 + plen);
    buf[0] = (src_port >> 8) & 0xff;
    buf[1] = src_port & 0xff;
    buf[2] = (dst_port >> 8) & 0xff;
    buf[3] = dst_port & 0xff;
    buf[4] = (ulen >> 8) & 0xff;
    buf[5] = ulen & 0xff;
    buf[6] = 0; /* checksum optional for IPv4 */
    buf[7] = 0;
    for (uint32_t i = 0; i < plen; i++)
        buf[8 + i] = ((const uint8_t *)payload)[i];

    return ipv4_send(dst_ip, IP_PROTO_UDP, buf, ulen);
}

int udp_recv(uint16_t local_port, uint32_t *src_ip, uint16_t *src_port,
             void *buf, uint32_t max) {
    rx_want_port = local_port;
    rx_have = 0;
    rx_plen = 0;

    /* Poll a few times; caller can loop */
    for (int k = 0; k < 4; k++) {
        uint8_t frame[1600];
        int len = net_recv(frame, sizeof(frame));
        if (len <= 0) continue;

        if (arp_handle_frame(frame, (uint32_t)len))
            continue;

        /* Let ipv4 dispatch (ICMP + UDP) */
        ipv4_handle_frame(frame, (uint32_t)len);
        if (rx_have)
            break;
    }

    if (!rx_have)
        return 0;

    uint32_t n = rx_plen;
    if (n > max) n = max;
    for (uint32_t i = 0; i < n; i++)
        ((uint8_t *)buf)[i] = rx_payload[i];
    if (src_ip) *src_ip = rx_src_ip;
    if (src_port) *src_port = rx_src_port;
    rx_have = 0;
    rx_want_port = 0;
    return (int)n;
}

/* ---- minimal DNS A query builder ---- */
static uint32_t build_dns_query(uint8_t *out, uint32_t max, const char *name) {
    if (max < 64) return 0;
    /* Header: id=0x1234, flags=0x0100 (RD), qdcount=1 */
    out[0] = 0x12; out[1] = 0x34;
    out[2] = 0x01; out[3] = 0x00;
    out[4] = 0x00; out[5] = 0x01; /* QD */
    out[6] = 0x00; out[7] = 0x00;
    out[8] = 0x00; out[9] = 0x00;
    out[10] = 0x00; out[11] = 0x00;

    uint32_t pos = 12;
    /* QNAME: labels */
    const char *p = name;
    while (*p && pos + 2 < max) {
        const char *dot = p;
        while (*dot && *dot != '.') dot++;
        uint8_t lablen = (uint8_t)(dot - p);
        if (lablen == 0 || lablen > 63) break;
        out[pos++] = lablen;
        for (uint8_t i = 0; i < lablen; i++)
            out[pos++] = (uint8_t)p[i];
        if (*dot == '.') p = dot + 1;
        else { p = dot; break; }
    }
    out[pos++] = 0; /* end of name */
    /* QTYPE=A (1), QCLASS=IN (1) */
    if (pos + 4 > max) return 0;
    out[pos++] = 0x00; out[pos++] = 0x01;
    out[pos++] = 0x00; out[pos++] = 0x01;
    return pos;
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

int udp_dns_test(const char *name) {
    if (!net_present()) {
        arch_write("dns: no net\n");
        return 0;
    }
    if (!name || !name[0])
        name = "example.com";

    uint8_t q[256];
    uint32_t qlen = build_dns_query(q, sizeof(q), name);
    if (qlen == 0) {
        arch_write("dns: query build failed\n");
        return 0;
    }

    uint16_t local = 12345; /* fixed ephemeral for simple test */

    uint32_t dns_ip = netcfg_dns();
    arch_write("DNS query ");
    arch_write(name);
    arch_write(" -> ");
    arp_print_ip(dns_ip);
    arch_write(":53\n");

    if (udp_send(local, dns_ip, UDP_PORT_DNS, q, qlen) < 0) {
        arch_write("dns: send failed\n");
        return 0;
    }

    /* Wait / poll for response */
    uint8_t resp[512];
    uint32_t src_ip = 0;
    uint16_t src_port = 0;
    int got = 0;
    for (int wait = 0; wait < 60 && !got; wait++) {
        for (volatile int s = 0; s < 40000; s++)
            ;
        int n = udp_recv(local, &src_ip, &src_port, resp, sizeof(resp));
        if (n > 0) {
            got = 1;
            arch_write("dns: reply ");
            dec((uint64_t)n);
            arch_write(" bytes from ");
            arp_print_ip(src_ip);
            arch_write(":");
            dec(src_port);
            arch_write("\n");
            /* Rough parse: look for A record (type 1) and print first IPv4 */
            if (n >= 12) {
                uint16_t ancount = ((uint16_t)resp[6] << 8) | resp[7];
                arch_write("dns: ancount=");
                dec(ancount);
                arch_write("\n");
                /* Scan for 0x00 0x01 (type A) followed by 0x00 0x01 (class) then TTL + rdlen=4 */
                for (int i = 12; i + 10 < n; i++) {
                    if (resp[i] == 0x00 && resp[i+1] == 0x01 &&
                        resp[i+2] == 0x00 && resp[i+3] == 0x01) {
                        uint16_t rdlen = ((uint16_t)resp[i+8] << 8) | resp[i+9];
                        if (rdlen == 4 && i + 14 <= n) {
                            uint32_t a = ((uint32_t)resp[i+10] << 24) |
                                         ((uint32_t)resp[i+11] << 16) |
                                         ((uint32_t)resp[i+12] << 8) |
                                         resp[i+13];
                            arch_write("dns: A ");
                            arp_print_ip(a);
                            arch_write("\n");
                            break;
                        }
                    }
                }
            }
            break;
        }
    }
    if (!got)
        arch_write("dns: timeout (no reply)\n");
    return got;
}
