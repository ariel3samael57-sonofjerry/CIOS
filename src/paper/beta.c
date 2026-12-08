#include <stdint.h>

double rolling_beta(const double *strat, const double *btc, size_t n, size_t win) {
    if (n < 2 || win < 2) return 0.0;
    double cov = 0.0, var = 0.0, mean_s = 0.0, mean_b = 0.0;
    for (size_t i = n > win ? n - win : 0; i < n; ++i) {
        mean_s += strat[i]; mean_b += btc[i];
    }
    size_t m = n > win ? win : n;
    mean_s /= m; mean_b /= m;
    for (size_t i = n > win ? n - win : 0; i < n; ++i) {
        double ds = strat[i] - mean_s, db = btc[i] - mean_b;
        cov += ds * db; var += db * db;
    }
    return var > 0.0 ? cov / var : 0.0;
}
