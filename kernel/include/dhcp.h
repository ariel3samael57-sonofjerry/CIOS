#pragma once
#include <stdint.h>

#define DHCP_CLIENT_PORT 68
#define DHCP_SERVER_PORT 67

/* Run DHCP DISCOVER → REQUEST. On success updates runtime net config
 * (self / mask / gw / dns) and returns 0. Returns -1 on failure/timeout. */
int  dhcp_discover(void);

/* Report current lease / config */
void dhcp_report(void);

void dhcp_init(void);
