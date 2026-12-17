int dynamic_leverage_scale(double equity, double notional, double cap) {
    double lev = notional / equity;
    if (lev > cap) return 0;
    if (equity < 0.05 * notional) return 0;
    return 1;
}
