/* Freestanding C11 adaptive ATR period selector for Kraken paper trailing stops */

#include <stddef.h>
#include <stdint.h>

#define ATR_PERIOD_MIN  5
#define ATR_PERIOD_MAX 30
#define ATR_PERIOD_DEF 14

/* Calculate adaptive ATR period based on relative price volatility.
 * volatility_bps: market volatility in basis points (1 bps = 0.01%).
 * high volatility -> shorter period for tighter trailing stop reaction.
 * low volatility -> longer period to prevent premature stopouts.
 */
uint32_t cios_kraken_adaptive_atr_period(uint32_t volatility_bps)
{
    if (volatility_bps == 0) {
        return ATR_PERIOD_MAX;
    }
    if (volatility_bps >= 500) {
        return ATR_PERIOD_MIN;
    }
    if (volatility_bps <= 50) {
        return ATR_PERIOD_MAX;
    }

    /* Linear interpolation between 50 bps (period 30) and 500 bps (period 5) */
    uint32_t span = 500 - 50;
    uint32_t offset = volatility_bps - 50;
    uint32_t period_range = ATR_PERIOD_MAX - ATR_PERIOD_MIN;
    uint32_t period_reduction = (offset * period_range) / span;

    return ATR_PERIOD_MAX - period_reduction;
}

/* Compute trailing stop distance in price units given ATR and volatility bps */
uint64_t cios_kraken_trailing_stop_distance(uint64_t atr_scaled, uint32_t volatility_bps, uint32_t mult_bps)
{
    uint32_t period = cios_kraken_adaptive_atr_period(volatility_bps);
    if (period == 0) {
        period = ATR_PERIOD_DEF;
    }

    /* multiplier in bps: 10000 = 1.0x */
    if (mult_bps == 0) {
        mult_bps = 15000; /* 1.5x default */
    }

    uint64_t weighted_atr = (atr_scaled * (uint64_t)mult_bps) / 10000ULL;
    return weighted_atr;
}
--- /dev/null
++ b/kernel/sim/paper_kraken_atr.h
#ifndef CIOS_SIM_PAPER_KRAKEN_ATR_H
#define CIOS_SIM_PAPER_KRAKEN_ATR_H

#include <stdint.h>

uint32_t cios_kraken_adaptive_atr_period(uint32_t volatility_bps);
uint64_t cios_kraken_trailing_stop_distance(uint64_t atr_scaled,
                                            uint32_t volatility_bps,
                                            uint32_t mult_bps);

#endif /* CIOS_SIM_PAPER_KRAKEN_ATR_H */
