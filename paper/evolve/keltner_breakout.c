/* paper-only keltner channel breakout indicator */
float keltner_breakout(float ema, float atr, float price, float mult) {
    float upper = ema + atr * mult;
    float lower = ema - atr * mult;
    if (price > upper) return 1.0f;
    if (price < lower) return -1.0f;
    return 0.0f;
}
