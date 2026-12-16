#include <stdint.h>

void fib_retrace(double high, double low, double *levels, size_t n) {
    if (n < 7 || !levels) return;
    double diff = high - low;
    levels[0] = high;
    levels[1] = high - 0.236 * diff;
    levels[2] = high - 0.382 * diff;
    levels[3] = high - 0.5 * diff;
    levels[4] = high - 0.618 * diff;
    levels[5] = high - 0.786 * diff;
    levels[6] = low;
}

double fib_retrace(double high, double low, double level) {
    return high - (high - low) * level;
}
