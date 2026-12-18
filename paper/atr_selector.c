int adaptive_atr_period(double vol) {
    if (vol > 1.0) return 21;
    if (vol > 0.5) return 14;
    return 7;
}
