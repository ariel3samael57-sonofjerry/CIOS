double vwap_deviation(const double *prices, const double *volumes, unsigned n) {
    double pv = 0.0, v = 0.0;
    for (unsigned i = 0; i < n; i++) {
        pv += prices[i] * volumes[i];
        v += volumes[i];
    }
    double vwap = v > 0.0 ? pv / v : 0.0;
    double dev = 0.0;
    for (unsigned i = 0; i < n; i++) dev += (prices[i] - vwap) * volumes[i];
    return v > 0.0 ? dev / v : 0.0;
}
