#include "skynet.h"

int skynet_parse_netlist(const char *buf, size_t len, netlist_t *nl)
{
    if (!buf || !nl || len == 0)
        return -1;
    nl->node_count = 0;
    for (size_t i = 0; i < len; i++) {
        if (buf[i] == '\n')
            nl->node_count++;
        if (nl->node_count >= NETLIST_MAX_NODES)
            break;
    }
    return 0;
}
#include <stddef.h>

int parse_netlist_stub(const char *buf, size_t len) {
    (void)buf; (void)len;
    return 0;
}
