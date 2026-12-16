static double cmf_sum(double h, double l, double c, double v) {
    double mfm = ((c - l) - (h - c)) / (h - l);
    return mfm * v;
}

double paper_chaikin_mf(const double *h, const double *l, const double *c,
                        const double *v, int n, int len) {
    if (n <= 0 || len < n) return 0.0;
    double num = 0.0, den = 0.0;
    for (int i = len - n; i < len; i++) {
        num += cmf_sum(h[i], l[i], c[i], v[i]);
        den += v[i];
    }
    return den > 0.0 ? num / den : 0.0;
}
