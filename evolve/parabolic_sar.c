#include "evolve.h"

double parabolic_sar_filter(double *prices, size_t n, double af) {
    if (n < 2) return 0.0;
    double sar = prices[0];
    double ep = prices[1];
    for (size_t i = 2; i < n; i++) {
        sar = sar + af * (ep - sar);
        if (prices[i] > ep) ep = prices[i];
    }
    return sar;
}
