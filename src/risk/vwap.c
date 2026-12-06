double vwap_deviation(const double *prices, const double *volumes, size_t n, double current) {
    double sum_pv = 0.0, sum_v = 0.0;
    for (size_t i = 0; i < n; ++i) {
        sum_pv += prices[i] * volumes[i];
        sum_v += volumes[i];
    }
    if (sum_v == 0.0) return 0.0;
    double vwap = sum_pv / sum_v;
    return current - vwap;
}
