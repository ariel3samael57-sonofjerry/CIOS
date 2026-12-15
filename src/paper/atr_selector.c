int cios_atr_period_select(double vol) {
    if (vol > 0.05) return 14;
    if (vol > 0.02) return 10;
    return 7;
}
