static double vwap(const double *p, const double *v, unsigned n) {
    double num = 0.0, den = 0.0;
    for (unsigned i = 0; i < n; ++i) {
        num += p[i] * v[i];
        den += v[i];
    }
    return den > 0.0 ? num / den : 0.0;
}
