/* paper-only ATRP normalization */
static double atrp(double atr, double close) {
    if (close <= 0.0) return 0.0;
    return (atr / close) * 100.0;
}

double paper_signal_scale(double raw, double atr, double close) {
    return raw / (1.0 + atrp(atr, close));
}
