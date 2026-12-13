/* paper-only; no mainnet, no secrets */
static double aroon_osc(const double *high, const double *low, int n, int period) {
    if (period <= 0 || n < period) return 0.0;
    int since_high = 0, since_low = 0;
    double max_h = high[n-period], min_l = low[n-period];
    for (int i = 1; i < period; ++i) {
        if (high[n-period+i] > max_h) { max_h = high[n-period+i]; since_high = i; }
        if (low[n-period+i] < min_l) { min_l = low[n-period+i]; since_low = i; }
    }
    double up = ((period - 1 - since_high) / (double)period) * 100.0;
    double dn = ((period - 1 - since_low) / (double)period) * 100.0;
    return up - dn;
}
/* paper-only Aroon; freestanding C11 */
static void aroon(double *high, double *low, size_t n, size_t p,
                  double *up, double *dn) {
    if (n < p) return;
    size_t i = n - 1, hu = i, lu = i;
    for (size_t k = i - p + 1; k <= i; ++k) {
        if (high[k] > high[hu]) hu = k;
        if (low[k] < low[lu]) lu = k;
    }
    *up = ((p - (i - hu)) * 100.0) / p;
    *dn = ((p - (i - lu)) * 100.0) / p;
}
