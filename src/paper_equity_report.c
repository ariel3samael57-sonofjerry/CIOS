#include "cios.h"

void paper_equity_stats(const backtest_t *bt, size_t n) {
    if (n > 50) n = 50;
    for (size_t i = 0; i < n; i++) {
        if (bt[i].mode != MODE_PAPER) continue;
        double ret = equity_curve_return(&bt[i]);
        double dd = max_drawdown(&bt[i]);
        cios_log("strat%zu ret=%.4f dd=%.4f\n", i, ret, dd);
    }
}
