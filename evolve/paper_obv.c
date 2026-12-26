double paper_obv(double close, double prev_close, double vol, double prev_obv) {
    if (close > prev_close) return prev_obv + vol;
    if (close < prev_close) return prev_obv - vol;
    return prev_obv;
}
int obv_confirm(long close, long prev, long vol, long *obv) {
    if (close > prev) *obv += vol;
    else if (close < prev) *obv -= vol;
    return (*obv > 0);
}
