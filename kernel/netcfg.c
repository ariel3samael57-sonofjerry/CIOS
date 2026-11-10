#include "include/netcfg.h"
#include "include/arp.h"
#include "include/arch_hal.h"
#include <stdint.h>

static uint32_t cfg_self = NET_IP_SELF;
static uint32_t cfg_gw   = NET_IP_GW;
static uint32_t cfg_mask = NET_IP_MASK;
static uint32_t cfg_dns  = 0x0A000203; /* 10.0.2.3 QEMU SLIRP DNS */
static int      cfg_ok   = 0;

void netcfg_init(void) {
    cfg_self = NET_IP_SELF;
    cfg_gw   = NET_IP_GW;
    cfg_mask = NET_IP_MASK;
    cfg_dns  = 0x0A000203;
    cfg_ok   = 0;
}

uint32_t netcfg_self(void) { return cfg_self; }
uint32_t netcfg_gw(void)   { return cfg_gw; }
uint32_t netcfg_mask(void) { return cfg_mask; }
uint32_t netcfg_dns(void)  { return cfg_dns; }
int      netcfg_configured(void) { return cfg_ok; }

void netcfg_set(uint32_t self, uint32_t mask, uint32_t gw, uint32_t dns) {
    cfg_self = self;
    cfg_mask = mask ? mask : NET_IP_MASK;
    cfg_gw   = gw   ? gw   : NET_IP_GW;
    cfg_dns  = dns  ? dns  : 0x0A000203;
    cfg_ok   = 1;
}

void netcfg_report(void) {
    arch_write("netcfg: self=");
    arp_print_ip(cfg_self);
    arch_write(" mask=");
    arp_print_ip(cfg_mask);
    arch_write(" gw=");
    arp_print_ip(cfg_gw);
    arch_write(" dns=");
    arp_print_ip(cfg_dns);
    arch_write(cfg_ok ? " (dhcp)\n" : " (default)\n");
}
