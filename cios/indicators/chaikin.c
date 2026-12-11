/* paper-only; no mainnet, no keys */
double cios_chaikin_mf(const double *h, const double *l, const double *c,
                       const double *v, int n, int len) {
    if (len < n || n < 1) return 0.0;
    double num = 0.0, den = 0.0;
    for (int i = len - n; i < len; ++i) {
        double m = ((c[i] - l[i]) - (h[i] - c[i])) / (h[i] - l[i]);
        if (h[i] == l[i]) m = 0.0;
        num += m * v[i];
        den += v[i];
    }
    return den > 0.0 ? num / den : 0.0;
}
