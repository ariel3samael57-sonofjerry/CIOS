#include "ichimoku.h"

int backtest_run(const double *prices, size_t n) {
    if (!ichimoku_cloud_filter(prices, n))
        return 0;
    /* paper only */
    return 1;
}
