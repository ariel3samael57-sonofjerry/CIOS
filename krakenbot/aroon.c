double aroon_osc(int period, const double *high, const double *low, int n) {
    if (n < period) return 0.0;
    int up = 0, dn = 0;
    double hmax = high[n-period], lmin = low[n-period];
    for (int i = n-period+1; i <= n; ++i) {
        if (high[i] > hmax) { hmax = high[i]; up = n-i; }
        if (low[i] < lmin) { lmin = low[i]; dn = n-i; }
    }
    double aup = 100.0 * (period - up) / period;
    double adn = 100.0 * (period - dn) / period;
    return aup - adn;
}
