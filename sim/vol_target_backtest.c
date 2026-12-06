#include "cios.h"

/* paper-only volatility targeting overlay backtest */
int vol_target_backtest(const double *rets, size_t n, double target_vol) {
    if (!rets || !n) return -1;
    /* TODO: compute realized vol, scale positions, log equity curve */
    (void)target_vol;
    return 0;
}
