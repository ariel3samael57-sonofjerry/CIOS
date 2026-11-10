#pragma once
#include <stdint.h>
#include "arp.h"  /* default NET_IP_* macros */

/* Runtime IPv4 configuration (defaults = QEMU user-net).
 * DHCP and future static config update these. */
uint32_t netcfg_self(void);
uint32_t netcfg_gw(void);
uint32_t netcfg_mask(void);
uint32_t netcfg_dns(void);
int      netcfg_configured(void);  /* 1 after successful DHCP or explicit set */

void netcfg_init(void);
void netcfg_set(uint32_t self, uint32_t mask, uint32_t gw, uint32_t dns);
void netcfg_report(void);
