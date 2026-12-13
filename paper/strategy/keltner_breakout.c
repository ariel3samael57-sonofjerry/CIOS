int keltner_breakout_filter(double price, double ema, double atr, double mult) {
    double upper = ema + atr * mult;
    double lower = ema - atr * mult;
    if (price > upper) return 1;
    if (price < lower) return -1;
    return 0;
}

static inline int keltner_breakout(uint64_t close, uint64_t upper, uint64_t lower) {
    if (close > upper) return 1;
    if (close < lower) return -1;
    return 0;
}
