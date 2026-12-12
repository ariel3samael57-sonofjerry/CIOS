int obv_divergence(int close, int vol, int prev_close, int prev_vol) {
    int obv = (close > prev_close) ? prev_vol + vol : prev_vol - vol;
    int div = (obv > prev_vol && close < prev_close) ? 1 : 0;
    return div; /* paper only */
}
