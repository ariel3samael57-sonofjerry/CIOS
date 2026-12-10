#include <stdint.h>

static const double fib_levels[6] = {0.0, 0.236, 0.382, 0.5, 0.618, 1.0};

void fib_scan(double high, double low, double *out_levels, uint32_t n) {
    if (n > 6) n = 6;
    double range = high - low;
    for (uint32_t i = 0; i < n; i++) {
        out_levels[i] = high - range * fib_levels[i];
    }
}
