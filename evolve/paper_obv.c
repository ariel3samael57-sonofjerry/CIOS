int obv_confirm(long close, long prev, long vol, long *obv) {
    if (close > prev) *obv += vol;
    else if (close < prev) *obv -= vol;
    return (*obv > 0);
}
