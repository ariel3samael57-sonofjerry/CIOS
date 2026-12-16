#include <stdint.h>

/* paper-only walk-forward with cost tiers */
static int32_t apply_cost_tier(int32_t pnl, uint32_t tier) {
    const int32_t fees[3] = {5, 15, 40};
    if (tier > 2) tier = 2;
    return pnl - fees[tier];
}

int32_t walkforward_cost(int32_t base_pnl, uint32_t tier) {
    if (base_pnl <= 0) return base_pnl;
    return apply_cost_tier(base_pnl, tier);
}
