#include <stdint.h>

static const double fib_retrace[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};

void paper_kraken_fib_levels(double high, double low, double *out_levels) {
    double range = high - low;
    for (int i = 0; i < 7; i++) out_levels[i] = high - range * fib_retrace[i];
}
