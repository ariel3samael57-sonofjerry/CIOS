static double paper_obv(double close, double vol, double prev_obv, double prev_close) {
    if (close > prev_close) return prev_obv + vol;
    if (close < prev_close) return prev_obv - vol;
    return prev_obv;
}
static double paper_accdist(double close, double high, double low, double vol, double prev) {
    double mfm = ((close - low) - (high - close)) / (high - low);
    return prev + mfm * vol;
}
