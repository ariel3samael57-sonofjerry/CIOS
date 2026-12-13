static double kraken_rolling_beta(const double *rets, const double *bench, size_t n, size_t window) {
    if (n < window) return 0.0;
    double cov = 0.0, var = 0.0;
    for (size_t i = n - window; i < n; ++i) {
        cov += rets[i] * bench[i];
        var += bench[i] * bench[i];
    }
    return var > 0.0 ? cov / var : 0.0;
}
