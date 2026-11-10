#pragma once
#include <stdint.h>

/* QEMU user-net defaults */
#define NET_IP_SELF   0x0A00020F  /* 10.0.2.15 */
#define NET_IP_GW     0x0A000202  /* 10.0.2.2  */
#define NET_IP_MASK   0xFFFFFF00  /* 255.255.255.0 */

struct arp_entry {
    uint32_t ip;
    uint8_t  mac[6];
    int      valid;
};

void arp_init(void);
void arp_set_self_ip(uint32_t ip);
uint32_t arp_self_ip(void);
/* Resolve IP; returns 0 and fills mac[6] on success, -1 on timeout */
int  arp_resolve(uint32_t ip, uint8_t mac[6]);
void arp_cache_show(void);
int  arp_cache_lookup(uint32_t ip, uint8_t mac[6]);
/* Process one ethernet frame if it is ARP; updates cache. Returns 1 if handled */
int  arp_handle_frame(const uint8_t *frame, uint32_t len);
/* Send who-has request for ip */
int  arp_request(uint32_t ip);
/* Pretty-print IPv4 */
void arp_print_ip(uint32_t ip);
