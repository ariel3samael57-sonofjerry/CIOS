double cios_ulcer_index(const double *dd, size_t n) {
    if (!n) return 0.0;
    double s = 0.0;
    for (size_t i = 0; i < n; ++i) {
        double d = dd[i];
        if (d < 0.0) d = -d;
        s += d * d;
    }
    return s / (double)n;
}
