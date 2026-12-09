#include <stddef.h>

/* paper-only backtest helper; no live, no keys */
int krakenbot_cross_validate_indicator(const double *series, size_t n) {
    if (!series || n < 2) return 0;
    /* cross-validation stub for indicators */
    return (series[n-1] > series[0]) ? 1 : -1;
}
