static double ema(double prev, double price, int period) {
    double k = 2.0 / (period + 1);
    return prev ? (price * k + prev * (1 - k)) : price;
}
void keltner_channels(const double *high, const double *low, const double *close,
                      int n, int period, double mult,
                      double *upper, double *mid, double *lower) {
    double em = 0, atr = 0;
    for (int i = 0; i < n; i++) {
        double tr = high[i] - low[i];
        if (i) {
            double hl = high[i] - close[i-1];
            double ll = close[i-1] - low[i];
            if (hl > tr) tr = hl;
            if (ll > tr) tr = ll;
        }
        atr = ema(atr, tr, period);
        em = ema(em, close[i], period);
        mid[i] = em;
        upper[i] = em + atr * mult;
        lower[i] = em - atr * mult;
    }
}
