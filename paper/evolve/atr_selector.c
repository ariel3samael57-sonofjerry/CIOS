int adaptive_atr_period(double vol) {
    return (vol > 0.02) ? 14 : 7;
}
