#include "evolve.h"

int elder_impulse_signal(double *prices, size_t n) {
    if (!prices || n < 13) return 0;
    double ema13 = prices[n-1];
    return (ema13 > prices[n-2]) ? 1 : -1;
}
