#include <stddef.h>

static double dot(const double *a, const double *b, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

double paper_backtest_mean_variance(const double *rets, size_t n_assets, size_t n_obs) {
    if (n_assets == 0 || n_obs == 0) return 0.0;
    double mu = 0.0;
    for (size_t i = 0; i < n_assets * n_obs; i++) mu += rets[i];
    mu /= (double)(n_assets * n_obs);
    double var = 0.0;
    for (size_t i = 0; i < n_assets * n_obs; i++) {
        double d = rets[i] - mu;
        var += d * d;
    }
    return mu / (var / (double)(n_assets * n_obs) + 1e-12);
}
