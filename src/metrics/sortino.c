double cios_sortino(double *r, size_t n, double thresh) {
    double sum = 0.0, ds = 0.0;
    for (size_t i = 0; i < n; ++i) {
        double d = r[i] - thresh;
        if (d < 0.0) ds += d * d;
        sum += r[i];
    }
    double mean = sum / (double)n;
    double dd = 0.0;
    if (ds > 0.0) {
        dd = ds / (double)n;
        for (int k = 0; k < 8; ++k) dd = (dd + ds / dd) * 0.5;
    }
    return dd > 0.0 ? mean / dd : 0.0;
}
