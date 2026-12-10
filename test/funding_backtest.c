#include <stdint.h>

static int funding_backtest_eth(void) {
    /* paper walk-forward on simulated kraken ETH pairs */
    return risk_funding_sizing(0);
}

/* paper backtest: funding-rate aware entry timing on perpetuals
 * simulated historical series only; no mainnet, no keys, no live
 */
static int32_t funding_aware_entry(const int32_t *funding, size_t n) {
    if (!funding || n < 2) return -1;
    int32_t best = 0;
    for (size_t i = 1; i < n; ++i) {
        if (funding[i] < funding[i-1]) best = (int32_t)i;
    }
    return best;
}
