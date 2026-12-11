#include <stdint.h>

static int32_t vol_breakout_walkforward(const int32_t *prices, int32_t n, int32_t lookback) {
    if (n < lookback + 2) return 0;
    int32_t wins = 0, trades = 0;
    for (int32_t i = lookback; i < n - 1; i++) {
        int32_t hi = prices[i - lookback];
        for (int32_t j = i - lookback + 1; j < i; j++) if (prices[j] > hi) hi = prices[j];
        if (prices[i] > hi && prices[i + 1] > prices[i]) { wins++; trades++; }
        else if (prices[i] > hi) trades++;
    }
    return (trades > 0) ? (wins * 10000 / trades) : 0;
}
#include "kernel.h"

/* paper-only walk-forward validation of multi-objective fitness weights */
void walk_forward_validate(void) {
    (void)0;
}
void walk_forward(double *params, int n, double *out) {
    for (int w = 0; w < n - 2; w++) {
        double best = 0.0;
        for (int i = w; i < w + 2; i++) {
            if (params[i] > best) best = params[i];
        }
        out[w] = best;
    }
}
