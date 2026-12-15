int kraken_rsi_adapt(int rsi, int base_lb) {
    if (rsi > 70) return base_lb / 2;
    if (rsi < 30) return base_lb * 2;
    return base_lb;
}
