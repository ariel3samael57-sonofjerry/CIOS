#pragma once
#include <stdint.h>

int  net_init(void);
int  net_present(void);
void net_report(void);
int  net_send(const void *frame, uint32_t len);
int  net_send_test(void);
/* RX: poll one frame into buf; returns length or 0 */
int  net_recv(void *buf, uint32_t max);
/* Drain up to n packets; returns count */
int  net_drain(int n);
/* Loopback-style: send test + poll briefly (may see host traffic) */
int  net_rx_test(void);
void net_mac(uint8_t out[6]);

int net_poll_stack(int max_pkts);
