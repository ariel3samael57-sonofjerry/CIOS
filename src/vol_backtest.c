#include <stdint.h>

static double realized_vol(const double *rets, size_t n) {
    double sum = 0.0, sq = 0.0;
    for (size_t i = 0; i < n; i++) { sum += rets[i]; sq += rets[i]*rets[i]; }
    double mean = sum / n;
    return (sq / n - mean*mean > 0) ? (sq / n - mean*mean) : 0.0;
}

double vol_target_size(const double *rets, size_t n, double target_vol) {
    double rv = realized_vol(rets, n);
    return (rv > 0.0) ? (target_vol / rv) : 0.0;
}

int walk_forward_backtest(const double *prices, size_t len, double target_vol, double *sizes) {
    if (len < 2) return 0;
    for (size_t i = 20; i < len; i += 20) {
        sizes[i] = vol_target_size(prices + i - 20, 20, target_vol);
    }
    return 1;
}
