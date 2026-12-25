#ifndef CIOS_KERNEL_CROSS_MOMENTUM_H
#define CIOS_KERNEL_CROSS_MOMENTUM_H

#define ASSET_BTC 0
#define ASSET_ETH 1
#define ASSET_SOL 2
#define ASSET_ARB 3

struct cross_momentum_state {
    long prices[4];
    long returns_bps[4];
    long lead_lag_diff[4];
};

int compute_cross_momentum(const long current_prices[4],
                           const long prev_prices[4],
                           struct cross_momentum_state *out_state);

#endif /* CIOS_KERNEL_CROSS_MOMENTUM_H */
