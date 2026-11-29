#pragma once
#include <stdint.h>

#define ETH_P_IPV6 0x86DD
#define IP6_PROTO_ICMPV6 58
#define IP6_PROTO_UDP 17
#define IP6_PROTO_TCP 6

/* An IPv6 address: 16 bytes, network order. */
typedef uint8_t ipv6_addr_t[16];

/* Our link-local address (fe80:: + EUI-64 from our MAC). Computed by
 * ipv6_init; valid after it runs. */
void ipv6_self(ipv6_addr_t out);
int ipv6_addr_eq(const ipv6_addr_t a, const ipv6_addr_t b);

void ipv6_init(void);

/* Parse one IPv6 header: version 6, payload length, hop limit,
 * 16-byte addrs, next header. Returns 0 on success, -1 on a bad
 * version, a truncated packet, or a payload length past the buffer. */
int ipv6_parse(const uint8_t *pkt, uint32_t len,
               ipv6_addr_t src, ipv6_addr_t dst,
               uint8_t *next_header, uint8_t *hop_limit,
               uint16_t *payload_len);

/* Build a 40-byte header into out (must hold 40 + plen). */
void ipv6_build(uint8_t *out, const ipv6_addr_t src, const ipv6_addr_t dst,
                uint8_t next_header, uint16_t plen, uint8_t hop_limit);

/* Send payload to dst (next-header proto). The neighbor MAC comes
 * from the static cache (ipv6_neigh_add); for an unknown dst the
 * frame goes to the solicited-node multicast MAC 33:33:ff:xx:xx:xx
 * (RFC 2464). Returns net_send's result, or -1. */
int ipv6_send(const ipv6_addr_t dst, uint8_t next_header,
              const void *payload, uint32_t plen);

/* Handle an ethernet frame if IPv6; returns 1 if consumed. ICMPv6
 * echo requests to us are answered; UDP/TCP payloads are parsed and
 * logged for now (a tcp6_handle is a later job). */
int ipv6_handle_frame(const uint8_t *frame, uint32_t len);

/* Remember a neighbor (dst -> mac); called for senders we hear from. */
void ipv6_neigh_add(const ipv6_addr_t ip, const uint8_t mac[6]);
int ipv6_neigh_lookup(const ipv6_addr_t ip, uint8_t mac[6]);

void ipv6_report(void);
