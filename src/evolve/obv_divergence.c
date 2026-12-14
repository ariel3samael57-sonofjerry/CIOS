#include "evolve.h"

int obv_divergence_signal(const double *prices, const double *volumes, size_t n) {
    if (n < 2) return 0;
    double obv = 0.0;
    for (size_t i = 1; i < n; i++) {
        if (prices[i] > prices[i-1]) obv += volumes[i];
        else if (prices[i] < prices[i-1]) obv -= volumes[i];
    }
    return (obv > 0.0) ? 1 : -1;
}
