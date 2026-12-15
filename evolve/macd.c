double cios_ema(const double *p, int n, double a) {
    double r = p[0];
    for (int i = 1; i < n; i++) r = a * p[i] + (1 - a) * r;
    return r;
}

void cios_macd(const double *prices, int len, double *macd, double *signal, double *hist) {
    if (len < 26) return;
    double ema12 = cios_ema(prices, 12, 2.0/13);
    double ema26 = cios_ema(prices, 26, 2.0/27);
    *macd = ema12 - ema26;
    static double macd_hist[9];
    for (int i = 0; i < 8; i++) macd_hist[i] = macd_hist[i+1];
    macd_hist[8] = *macd;
    *signal = cios_ema(macd_hist, 9, 2.0/10);
    *hist = *macd - *signal;
}
