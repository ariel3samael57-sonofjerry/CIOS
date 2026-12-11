#include <stdint.h>

/* paper-only fib retracement for walk-forward */
void krakenbot_fib_levels(double high, double low, double *levels) {
    double diff = high - low;
    levels[0] = high - 0.236 * diff;
    levels[1] = high - 0.382 * diff;
    levels[2] = high - 0.5 * diff;
    levels[3] = high - 0.618 * diff;
    levels[4] = high - 0.786 * diff;
}
