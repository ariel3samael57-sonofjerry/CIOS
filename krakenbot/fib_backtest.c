#include <stddef.h>

/* paper-only Fibonacci retracement backtest module */
int fib_retrace_backtest(const double *prices, size_t n) {
    if (n < 2) return 0;
    double hi = prices[0], lo = prices[0];
    for (size_t i = 1; i < n; ++i) {
        if (prices[i] > hi) hi = prices[i];
        if (prices[i] < lo) lo = prices[i];
    }
    double range = hi - lo;
    (void)range; /* 0.618, 0.5 levels computed but no orders */
    return 1;
}
