#include <stdint.h>

static double mean_reversion_backtest(const double *spreads, size_t n, double threshold) {
    double pnl = 0.0;
    for (size_t i = 1; i < n; ++i) {
        double z = spreads[i] - spreads[i-1];
        if (z > threshold) pnl -= z;
        else if (z < -threshold) pnl += z;
    }
    return pnl;
}
