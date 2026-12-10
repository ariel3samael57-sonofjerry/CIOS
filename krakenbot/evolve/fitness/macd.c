static double ema(double *p, int n, int len) {
    double k = 2.0 / (len + 1), e = p[0];
    for (int i = 1; i < n; i++) e = p[i] * k + e * (1 - k);
    return e;
}
double macd(double *prices, int n) {
    if (n < 26) return 0.0;
    double m = ema(prices, n, 12) - ema(prices, n, 26);
    return m;
}
/* paper-only MACD crossover for evolve fitness */
int macd_crossover(double m, double s) {
    static double pm = 0, ps = 0;
    int x = ((pm < ps && m > s) || (pm > ps && m < s));
    pm = m; ps = s;
    return x;
}
