/* paper-only CMF for backtests; no live, no keys */
static double cmf(const double *h, const double *l, const double *c,
                  const double *v, int n, int len) {
    if (n <= 0 || len < n) return 0.0;
    double num = 0.0, den = 0.0;
    for (int i = len - n; i < len; ++i) {
        double mfm = ((c[i] - l[i]) - (h[i] - c[i])) / (h[i] - l[i]);
        if (h[i] == l[i]) mfm = 0.0;
        num += mfm * v[i];
        den += v[i];
    }
    return den > 0.0 ? num / den : 0.0;
}
