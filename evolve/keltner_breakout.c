/* paper only: Keltner channel breakout indicator */
double keltner_breakout(double price, double ema, double atr) {
    if (atr <= 0.0) return 0.0;
    double upper = ema + 2.0 * atr;
    double lower = ema - 2.0 * atr;
    if (price > upper) return 1.0;
    if (price < lower) return -1.0;
    return 0.0;
}
