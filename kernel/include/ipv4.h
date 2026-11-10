#pragma once
#include <stdint.h>

#define ETH_P_IP   0x0800
#define IP_PROTO_ICMP 1
#define IP_PROTO_UDP  17
#define IP_PROTO_TCP  6

uint16_t ip_checksum(const void *data, uint32_t len);

/* Build and send IPv4 packet (resolves ARP for dst or gateway).
 * payload is protocol data after IP header. */
int ipv4_send(uint32_t dst_ip, uint8_t proto,
              const void *payload, uint32_t plen);

/* Handle ethernet frame if IPv4; returns 1 if consumed */
int ipv4_handle_frame(const uint8_t *frame, uint32_t len);

/* ICMP echo (ping). count packets, timeout-ish via polls.
 * Returns number of replies received. */
int icmp_ping(uint32_t dst_ip, int count);

void ipv4_init(void);
