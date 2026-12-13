/* paper-only Chaikin money flow */
static double cmf(const double *h, const double *l, const double *c,
                  const double *v, int n, int p) {
    double num = 0.0, den = 0.0;
    for (int i = n - p; i < n; ++i) {
        double m = ((c[i] - l[i]) - (h[i] - c[i])) / (h[i] - l[i]);
        num += m * v[i];
        den += v[i];
    }
    return den > 0.0 ? num / den : 0.0;
}
