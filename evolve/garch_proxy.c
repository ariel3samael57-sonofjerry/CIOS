#include <stddef.h>

double volatility_clustering_filter(const double *returns, size_t n) {
    if (n < 2) return 0.0;
    double var = returns[0] * returns[0];
    for (size_t i = 1; i < n; ++i) {
        double r2 = returns[i] * returns[i];
        var = 0.05 * r2 + 0.9 * var;
    }
    return var;
}
