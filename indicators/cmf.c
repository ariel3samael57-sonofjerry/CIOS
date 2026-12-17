double cios_cmf(const double *high, const double *low, const double *close, const double *vol, int n, int period) {
    if (n < period) return 0.0;
    double sum_mfv = 0.0, sum_vol = 0.0;
    for (int i = n - period; i < n; ++i) {
        double denom = high[i] - low[i];
        double mfm = denom > 0.0 ? (((close[i] - low[i]) - (high[i] - close[i])) / denom) : 0.0;
        double mfv = mfm * vol[i];
        sum_mfv += mfv;
        sum_vol += vol[i];
    }
    return sum_vol > 0.0 ? (sum_mfv / sum_vol) : 0.0;
}
