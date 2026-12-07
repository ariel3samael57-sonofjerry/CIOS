#include <stdint.h>

/* paper-only RSI mean-reversion walk-forward backtest harness */
int32_t walkforward_rsi_backtest(const double *prices, size_t n,
                                 double *equity_curve) {
    if (!prices || !equity_curve || n < 14) return -1;
    /* TODO: implement RSI(14) + mean-reversion logic, walk-forward folds */
    equity_curve[0] = 1.0;
    return 0;
}
