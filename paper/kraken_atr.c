/* paper-only simulator */
double kraken_adaptive_atr_mult(double atr, double vol) {
    if (atr <= 0.0) return 2.0;
    double m = 1.5 + (vol / atr) * 0.5;
    if (m < 1.2) m = 1.2;
    if (m > 4.0) m = 4.0;
    return m;
}
