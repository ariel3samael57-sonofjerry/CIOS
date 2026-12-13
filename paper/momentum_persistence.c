#include <stddef.h>

double momentum_persistence(const double *prices, size_t n) {
    if (n < 2) return 0.0;
    double m = prices[n-1] - prices[n-2];
    return (m > 0.0 && prices[n-1] > prices[n-2]) ? m : 0.0;
}
