/* IPv6 header parse/build (M7 #193). Modelled on kernel/ipv4.c:
 * ipv6_send builds Ethernet + IPv6 header + payload, ipv6_handle_frame
 * dispatches ICMPv6 (echo reply), UDP/TCP (parsed + logged for now).
 * No DHCPv6 yet: our address is link-local, fe80:: + EUI-64 from our
 * MAC. Neighbors are kept in a small static cache; an unknown dst is
 * sent to its solicited-node multicast MAC (RFC 2464). */
#include "include/ipv6.h"
#include "include/ipv4.h" /* ip_checksum */
#include "include/net.h"
#include "include/journal.h"
#include "include/arch_hal.h"
#include <stdint.h>

#define IPV6_NEIGH_MAX 8
#define IPV6_HOP_LIMIT 64

static ipv6_addr_t self_addr;
static int self_ok;

static struct {
    ipv6_addr_t ip;
    uint8_t mac[6];
    int valid;
} neigh[IPV6_NEIGH_MAX];

int ipv6_addr_eq(const ipv6_addr_t a, const ipv6_addr_t b) {
    for (int i = 0; i < 16; i++)
        if (a[i] != b[i]) return 0;
    return 1;
}

static void addr_copy(ipv6_addr_t dst, const ipv6_addr_t src) {
    for (int i = 0; i < 16; i++) dst[i] = src[i];
}

void ipv6_self(ipv6_addr_t out) {
    addr_copy(out, self_addr);
}

void ipv6_init(void) {
    uint8_t m[6];
    net_mac(m);
    /* fe80::/10 link-local + EUI-64 interface identifier. The U/L bit
     * (mac[0] bit 1) is flipped per RFC 4291. */
    self_addr[0] = 0xfe; self_addr[1] = 0x80;
    for (int i = 2; i < 8; i++) self_addr[i] = 0;
    self_addr[8] = m[0] ^ 0x02;
    self_addr[9] = m[1];
    self_addr[10] = m[2];
    self_addr[11] = 0xff;
    self_addr[12] = 0xfe;
    self_addr[13] = m[3];
    self_addr[14] = m[4];
    self_addr[15] = m[5];
    self_ok = 1;
    for (int i = 0; i < IPV6_NEIGH_MAX; i++) neigh[i].valid = 0;
}

int ipv6_parse(const uint8_t *pkt, uint32_t len,
               ipv6_addr_t src, ipv6_addr_t dst,
               uint8_t *next_header, uint8_t *hop_limit,
               uint16_t *payload_len) {
    if (len < 40) return -1;
    if ((pkt[0] >> 4) != 6) return -1; /* version */
    uint16_t plen = ((uint16_t)pkt[4] << 8) | pkt[5];
    if ((uint32_t)40 + plen > len) return -1;
    for (int i = 0; i < 16; i++) {
        src[i] = pkt[8 + i];
        dst[i] = pkt[24 + i];
    }
    *next_header = pkt[6];
    *hop_limit = pkt[7];
    *payload_len = plen;
    return 0;
}

void ipv6_build(uint8_t *out, const ipv6_addr_t src, const ipv6_addr_t dst,
                uint8_t next_header, uint16_t plen, uint8_t hop_limit) {
    out[0] = 0x60; /* version 6, traffic class 0, flow label 0 */
    out[1] = 0; out[2] = 0; out[3] = 0;
    out[4] = (plen >> 8) & 0xff;
    out[5] = plen & 0xff;
    out[6] = next_header;
    out[7] = hop_limit;
    for (int i = 0; i < 16; i++) {
        out[8 + i] = src[i];
        out[24 + i] = dst[i];
    }
}

void ipv6_neigh_add(const ipv6_addr_t ip, const uint8_t mac[6]) {
    int slot = -1;
    for (int i = 0; i < IPV6_NEIGH_MAX; i++) {
        if (neigh[i].valid && ipv6_addr_eq(neigh[i].ip, ip)) {
            slot = i;
            break;
        }
        if (!neigh[i].valid && slot < 0) slot = i;
    }
    if (slot < 0) slot = 0; /* cache full: evict the oldest slot */
    addr_copy(neigh[slot].ip, ip);
    for (int i = 0; i < 6; i++) neigh[slot].mac[i] = mac[i];
    neigh[slot].valid = 1;
}

int ipv6_neigh_lookup(const ipv6_addr_t ip, uint8_t mac[6]) {
    for (int i = 0; i < IPV6_NEIGH_MAX; i++) {
        if (neigh[i].valid && ipv6_addr_eq(neigh[i].ip, ip)) {
            for (int j = 0; j < 6; j++) mac[j] = neigh[i].mac[j];
            return 0;
        }
    }
    return -1;
}

int ipv6_send(const ipv6_addr_t dst, uint8_t next_header,
              const void *payload, uint32_t plen) {
    if (!net_present() || plen > 1400)
        return -1;
    if (!self_ok) ipv6_init();

    uint8_t dst_mac[6];
    if (ipv6_neigh_lookup(dst, dst_mac) < 0) {
        /* Unknown neighbor: solicited-node multicast MAC (RFC 2464).
         * The peer's solicited-node multicast address is
         * ff02::1:ffxx:xxxx, where xx:xxxx are the low 24 bits of dst. */
        dst_mac[0] = 0x33; dst_mac[1] = 0x33; dst_mac[2] = 0xff;
        dst_mac[3] = dst[13]; dst_mac[4] = dst[14]; dst_mac[5] = dst[15];
    }

    uint8_t src_mac[6];
    net_mac(src_mac);

    uint8_t frame[1514];
    for (int i = 0; i < 6; i++) frame[i] = dst_mac[i];
    for (int i = 0; i < 6; i++) frame[6 + i] = src_mac[i];
    frame[12] = 0x86; frame[13] = 0xDD;

    ipv6_build(frame + 14, self_addr, dst, next_header,
               (uint16_t)plen, IPV6_HOP_LIMIT);
    for (uint32_t i = 0; i < plen; i++)
        frame[14 + 40 + i] = ((const uint8_t *)payload)[i];

    uint32_t flen = 14 + 40 + plen;
    if (flen < 60) {
        for (uint32_t i = flen; i < 60; i++) frame[i] = 0;
        flen = 60;
    }
    return net_send(frame, flen);
}

/* ICMPv6 checksum: one's complement over the pseudo-header
 * (src + dst + payload length + 3 zero bytes + next header) plus the
 * ICMPv6 message. */
static uint16_t icmp6_checksum(const ipv6_addr_t src, const ipv6_addr_t dst,
                               const uint8_t *msg, uint32_t mlen) {
    uint8_t buf[40 + 1400];
    for (int i = 0; i < 16; i++) {
        buf[i] = src[i];
        buf[16 + i] = dst[i];
    }
    buf[32] = (mlen >> 24) & 0xff;
    buf[33] = (mlen >> 16) & 0xff;
    buf[34] = (mlen >> 8) & 0xff;
    buf[35] = mlen & 0xff;
    buf[36] = 0; buf[37] = 0; buf[38] = 0;
    buf[39] = IP6_PROTO_ICMPV6;
    for (uint32_t i = 0; i < mlen; i++) buf[40 + i] = msg[i];
    return ip_checksum(buf, 40 + mlen);
}

/* ICMPv6: echo request (128) to us -> echo reply (129). Returns 1 if
 * handled, 2 for an echo reply, 0 otherwise. */
static int icmp6_handle(const uint8_t *msg, uint32_t mlen,
                        const ipv6_addr_t src, const ipv6_addr_t dst) {
    if (mlen < 8) return 0;
    uint8_t type = msg[0];
    if (type == 128 && ipv6_addr_eq(dst, self_addr)) {
        /* Echo request -> reply: same payload, type 129, checksum
         * recomputed over the swapped pseudo-header. */
        uint8_t buf[1400];
        if (mlen > sizeof(buf)) return 1;
        for (uint32_t i = 0; i < mlen; i++) buf[i] = msg[i];
        buf[0] = 129;
        buf[2] = 0; buf[3] = 0;
        uint16_t cs = icmp6_checksum(self_addr, src, buf, mlen);
        buf[2] = (cs >> 8) & 0xff;
        buf[3] = cs & 0xff;
        ipv6_send(src, IP6_PROTO_ICMPV6, buf, mlen);
        return 1;
    }
    if (type == 129) return 2;
    return 0;
}

int ipv6_handle_frame(const uint8_t *frame, uint32_t len) {
    if (len < 14 + 40) return 0;
    uint16_t eth = ((uint16_t)frame[12] << 8) | frame[13];
    if (eth != ETH_P_IPV6) return 0;

    ipv6_addr_t src, dst;
    uint8_t next_header, hop_limit;
    uint16_t plen;
    if (ipv6_parse(frame + 14, len - 14, src, dst,
                   &next_header, &hop_limit, &plen) < 0)
        return 0;
    (void)hop_limit;

    /* Learn the sender's MAC so replies go unicast. */
    if (src[0] != 0xff)
        ipv6_neigh_add(src, frame + 6);

    const uint8_t *payload = frame + 14 + 40;
    if (next_header == IP6_PROTO_ICMPV6) {
        icmp6_handle(payload, plen, src, dst);
        return 1;
    }
    if (next_header == IP6_PROTO_UDP) {
        journal_log(0, "ipv6 udp (no udp6 handler yet)");
        return 1;
    }
    if (next_header == IP6_PROTO_TCP) {
        journal_log(0, "ipv6 tcp (no tcp6 handler yet)");
        return 1;
    }
    return 1;
}

static void hex4(uint16_t v) {
    const char *h = "0123456789abcdef";
    char c[5] = { h[(v >> 12) & 0xf], h[(v >> 8) & 0xf],
                  h[(v >> 4) & 0xf], h[v & 0xf], 0 };
    arch_write(c);
}

void ipv6_report(void) {
    if (!self_ok) ipv6_init();
    arch_write("ipv6: self=");
    for (int i = 0; i < 8; i++) {
        uint16_t g = ((uint16_t)self_addr[2 * i] << 8) | self_addr[2 * i + 1];
        hex4(g);
        if (i < 7) arch_write(":");
    }
    int n = 0;
    for (int i = 0; i < IPV6_NEIGH_MAX; i++)
        if (neigh[i].valid) n++;
    arch_write(" neigh=");
    char c[2] = { (char)('0' + n), 0 };
    arch_write(c);
    arch_write("\n");
}
