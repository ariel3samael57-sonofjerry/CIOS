int keltner_breakout(double close, double ema, double atr, double mult) {
    double upper = ema + atr * mult;
    if (close > upper) return 1;
    double lower = ema - atr * mult;
    if (close < lower) return -1;
    return 0;
}
