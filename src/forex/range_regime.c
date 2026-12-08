int range_regime(double adx, double rw, double atr, double bb_pctl) {
    if (adx >= 20) return 0;
    if (rw >= 1.5 * atr) return 0;
    if (bb_pctl >= 30) return 0;
    return 1;
}
