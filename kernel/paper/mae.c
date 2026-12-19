#include "mae.h"
#include <stddef.h>
#include <limits.h>

struct mae_tracker {
    long long entry_price;
    long long worst_price;
    int initialized;
};

static struct mae_tracker g_tracker = {0};

void mae_init(long long entry_price)
{
    g_tracker.entry_price = entry_price;
    g_tracker.worst_price = entry_price;
    g_tracker.initialized = 1;
}

void mae_update(long long current_price)
{
    if (!g_tracker.initialized)
        return;

    long long diff = current_price - g_tracker.entry_price;
    long long worst_diff = g_tracker.worst_price - g_tracker.entry_price;

    if (diff < worst_diff)
        g_tracker.worst_price = current_price;
}

long long mae_get(void)
{
    if (!g_tracker.initialized)
        return 0;

    return g_tracker.worst_price - g_tracker.entry_price;
}

long long mae_get_pct_bps(void)
{
    if (!g_tracker.initialized || g_tracker.entry_price == 0)
        return 0;

    long long mae = g_tracker.worst_price - g_tracker.entry_price;
    return (mae * 10000LL) / g_tracker.entry_price;
}

void mae_reset(void)
{
    g_tracker.initialized = 0;
    g_tracker.entry_price = 0;
    g_tracker.worst_price = 0;
}

int mae_is_initialized(void)
{
    return g_tracker.initialized;
}
