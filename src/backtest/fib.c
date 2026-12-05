#include <stdint.h>

/* paper-only fib retrace for backtest screening */
void fib_retrace(double high, double low, double *levels, int n) {
    if (high <= low || n < 6) return;
    double diff = high - low;
    levels[0] = high;
    levels[1] = high - 0.236 * diff;
    levels[2] = high - 0.382 * diff;
    levels[3] = high - 0.5 * diff;
    levels[4] = high - 0.618 * diff;
    levels[5] = low;
}
