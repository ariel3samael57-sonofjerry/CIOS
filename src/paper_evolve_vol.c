#include <stdint.h>

/* paper-only volatility cluster position sizing */
uint32_t paper_vol_cluster_size(uint32_t vol, uint32_t base)
{
    if (vol < 10) return base / 2;
    if (vol < 30) return base;
    if (vol < 60) return base * 2;
    return base / 4;
}
