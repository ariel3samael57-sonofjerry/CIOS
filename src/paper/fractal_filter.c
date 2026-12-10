#include <stdint.h>

static double fractal_dim(uint64_t len, double hurst) {
    return 2.0 - hurst;
}

int paper_strategy_filter(uint64_t len, double hurst) {
    double d = fractal_dim(len, hurst);
    return (d > 1.3 && d < 1.7) ? 1 : 0;
}
