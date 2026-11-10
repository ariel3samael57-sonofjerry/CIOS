#pragma once
#include <stdint.h>

#define UDP_PORT_DNS 53

/* Send UDP datagram. src_port local, dst_ip/dst_port remote.
 * Returns 0 on TX success, -1 on failure. */
int udp_send(uint16_t src_port, uint32_t dst_ip, uint16_t dst_port,
             const void *payload, uint32_t plen);

/* Poll for one UDP datagram destined to local_port.
 * Copies up to max bytes of payload into buf.
 * On success fills *src_ip / *src_port and returns payload length.
 * Returns 0 if none, -1 on error. */
int udp_recv(uint16_t local_port, uint32_t *src_ip, uint16_t *src_port,
             void *buf, uint32_t max);

/* Convenience: DNS A-query test against QEMU SLIRP DNS (10.0.2.3).
 * Sends query for name, waits for reply. Returns 1 if any response, 0 otherwise. */
int udp_dns_test(const char *name);

void udp_init(void);
