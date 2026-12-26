double obv_filter(double close, double vol, double prev_close, double prev_obv) {
    if (close > prev_close) return prev_obv + vol;
    if (close < prev_close) return prev_obv - vol;
    return prev_obv;
}
