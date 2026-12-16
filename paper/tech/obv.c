double obv(double close, double vol, double prev_obv, double prev_close) {
    if (close > prev_close) return prev_obv + vol;
    if (close < prev_close) return prev_obv - vol;
    return prev_obv;
}
