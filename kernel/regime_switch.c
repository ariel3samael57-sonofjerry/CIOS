#include "backtest.h"

int regime_switch_backtest(const double *prices, size_t n, double *pnl) {
    if (!prices || !pnl || n < 2) return -1;
    double pos = 0.0;
    for (size_t i = 1; i < n; i++) {
        double r = (prices[i] - prices[i-1]) / prices[i-1];
        if (r > 0.01) pos = 1.0; else if (r < -0.01) pos = -1.0;
        pnl[i] = pos * r;
    }
    return 0;
}
