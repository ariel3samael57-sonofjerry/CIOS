/* SPDX-License-Identifier: MIT
 * Liquidity-adjusted execution cost model.
 * Freestanding C11 implementation, no libc dependencies.
 */

#include <stdint.h>

/* Adjust execution cost based on available liquidity.
 *
 * base_cost      – nominal cost when liquidity is at its maximum.
 * liquidity      – current available liquidity (units).
 * max_liquidity  – maximum possible liquidity for the market.
 *
 * The model scales cost linearly from base_cost (when liquidity == max_liquidity)
 * up to 2 * base_cost (when liquidity == 0). Values of liquidity greater than
 * max_liquidity are clamped to max_liquidity. If max_liquidity is zero, the
 * function returns base_cost to avoid division by zero.
 *
 * Returns the adjusted cost as a 64‑bit unsigned integer.
 */
static inline uint64_t liquidity_adjusted_cost(uint64_t base_cost,
                                               uint64_t liquidity,
                                               uint64_t max_liquidity)
{
    if (max_liquidity == 0)
        return base_cost;

    if (liquidity > max_liquidity)
        liquidity = max_liquidity;

    /* Scale factor = (2*max_liquidity - liquidity) / max_liquidity */
    uint64_t scale_num = (max_liquidity << 1) - liquidity; /* 2*max - liq */

    __uint128_t prod = ( __uint128_t ) base_cost * ( __uint128_t ) scale_num;
    uint64_t result = (uint64_t)(prod / max_liquidity);
    return result;
}

/* Public API */
uint64_t compute_execution_cost(uint64_t base_cost,
                                uint64_t liquidity,
                                uint64_t max_liquidity)
{
    return liquidity_adjusted_cost(base_cost, liquidity, max_liquidity);
}
/* End of file */
