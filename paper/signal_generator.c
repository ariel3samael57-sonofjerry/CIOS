#include <stdint.h>

static double fib_levels[5] = {0.236, 0.382, 0.5, 0.618, 0.786};

int32_t paper_signal(double high, double low, double close) {
    double range = high - low;
    double level = low + range * fib_levels[3];
    if (close > level) return 1;
    if (close < level) return -1;
    return 0;
}
