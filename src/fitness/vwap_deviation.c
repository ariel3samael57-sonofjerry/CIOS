double vwap_deviation(const double *p, const double *v, size_t n) {
    double pv = 0.0, vv = 0.0;
    for (size_t i = 0; i < n; i++) { pv += p[i] * v[i]; vv += v[i]; }
    double vwap = vv > 0.0 ? pv / vv : 0.0;
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) sum += (p[i] - vwap) * (p[i] - vwap) * v[i];
    return vv > 0.0 ? sum / vv : 0.0;
}
