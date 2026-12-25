/* Freestanding cross-asset momentum calculation (BTC/ETH/SOL/ARB paper universe) */

#define ASSET_COUNT 4
#define BTC_IDX 0
#define ETH_IDX 1
#define SOL_IDX 2
#define ARB_IDX 3

struct cross_momentum_state {
    long prices[ASSET_COUNT];
    long returns_bps[ASSET_COUNT];
    long lead_lag_diff[ASSET_COUNT];
};

static inline long calc_return_bps(long p_new, long p_old)
{
    if (p_old <= 0)
        return 0;
    return ((p_new - p_old) * 10000L) / p_old;
}

int compute_cross_momentum(const long current_prices[ASSET_COUNT],
                           const long prev_prices[ASSET_COUNT],
                           struct cross_momentum_state *out_state)
{
    long btc_ret;
    int i;

    if (!current_prices || !prev_prices || !out_state)
        return -1;

    for (i = 0; i < ASSET_COUNT; ++i) {
        if (current_prices[i] <= 0 || prev_prices[i] <= 0)
            return -2;
        out_state->prices[i] = current_prices[i];
        out_state->returns_bps[i] = calc_return_bps(current_prices[i], prev_prices[i]);
    }

    /* BTC acts as primary leader signal */
    btc_ret = out_state->returns_bps[BTC_IDX];
    out_state->lead_lag_diff[BTC_IDX] = 0;

    /* Relative momentum against BTC leader:
     * Positive diff indicates laggard has room to catch up (or leader outpaced lagger) */
    out_state->lead_lag_diff[ETH_IDX] = btc_ret - out_state->returns_bps[ETH_IDX];
    out_state->lead_lag_diff[SOL_IDX] = btc_ret - out_state->returns_bps[SOL_IDX];
    out_state->lead_lag_diff[ARB_IDX] = btc_ret - out_state->returns_bps[ARB_IDX];

    return 0;
}

#undef ASSET_COUNT
