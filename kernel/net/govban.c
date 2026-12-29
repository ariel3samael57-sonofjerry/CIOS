#include <stdint.h>

struct ip_set {
    uint32_t *ips;
    size_t len;
};

static struct ip_set gov_set, local_set, tor_set;

int cios_govban_filter(uint32_t ip, int hook)
{
    size_t i;
    for (i = 0; i < gov_set.len; i++)
        if (gov_set.ips[i] == ip) return 1;
    for (i = 0; i < local_set.len; i++)
        if (local_set.ips[i] == ip) return 1;
    for (i = 0; i < tor_set.len; i++)
        if (tor_set.ips[i] == ip) return 1;
    return 0;
}
