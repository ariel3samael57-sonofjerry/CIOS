/* paper-only simulator */
double kraken_adaptive_atr_mult(double atr, double vol) {
static uint32_t adaptive_atr_period(double vol, uint32_t base) {
    if (vol < 0.5) return base + 5;
    if (vol > 2.0) return base - 3;
    return base;
}

    if (atr <= 0.0) return 2.0;
    double m = 1.5 + (vol / atr) * 0.5;
    if (m < 1.2) m = 1.2;
    if (m > 4.0) m = 4.0;
    return m;
}
