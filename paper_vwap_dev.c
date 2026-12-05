double paper_vwap_dev(const double *p, const double *v, size_t n) {
    double vw = 0.0, tv = 0.0;
    for (size_t i = 0; i < n; i++) { vw += p[i] * v[i]; tv += v[i]; }
    double mean = tv > 0.0 ? vw / tv : 0.0;
    double dev = 0.0;
    for (size_t i = 0; i < n; i++) dev += (p[i] - mean) * v[i];
    return tv > 0.0 ? dev / tv : 0.0;
}
