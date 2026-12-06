/* paper-only stochastic oscillator backtest */
static double stoch_k(const double *h, const double *l, const double *c,
                      int n, int p, int i) {
    if (i < p - 1) return 50.0;
    double hh = h[i], ll = l[i];
    for (int j = i - p + 1; j <= i; ++j) {
        if (h[j] > hh) hh = h[j];
        if (l[j] < ll) ll = l[j];
    }
    double den = hh - ll;
    return den > 0.0 ? 100.0 * (c[i] - ll) / den : 50.0;
}
