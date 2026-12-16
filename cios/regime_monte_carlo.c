#include "cios.h"

static int regime_switch_mc(const double *returns, size_t n, size_t steps) {
    double sum = 0.0;
    for (size_t i = 0; i < steps; i++) {
        size_t idx = (i * 17u) % n;
        sum += returns[idx] * (1.0 + (i & 1 ? -0.01 : 0.01));
    }
    return (int)(sum * 100.0);
}

int paper_walkforward(const double *series, size_t len) {
    if (len < 2) return 0;
    return regime_switch_mc(series, len, len / 2);
}
