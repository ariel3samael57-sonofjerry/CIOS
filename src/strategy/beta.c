/* paper only; rolling beta for strategy eval */
static double mean(const double *x, size_t n) {
    double s = 0.0; for (size_t i = 0; i < n; i++) s += x[i]; return s / n;
}
double cios_beta(const double *a, const double *m, size_t n, size_t w) {
    if (n < w || w < 2) return 0.0;
    double ma = mean(a + n - w, w), mm = mean(m + n - w, w);
    double cov = 0.0, var = 0.0;
    for (size_t i = n - w; i < n; i++) {
        double da = a[i] - ma, dm = m[i] - mm;
        cov += da * dm; var += dm * dm;
    }
    return var > 0.0 ? cov / var : 0.0;
}
