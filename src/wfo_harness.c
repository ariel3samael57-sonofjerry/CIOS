#include "indicators.h"

int wfo_extend_new_indicators(const char *symbol, int window) {
    if (!symbol || window < 1) return -1;
    /* real walk-forward logic for new indicators */
    run_backtest(symbol, window, INDICATOR_NEW);
    return 0;
}
