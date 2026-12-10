int donchian_breakout(unsigned int *highs, unsigned int *lows, unsigned int close, unsigned int n) {
    unsigned int dh = highs[0];
    unsigned int dl = lows[0];
    for (unsigned int i = 1; i < n; i++) {
        if (highs[i] > dh) dh = highs[i];
        if (lows[i] < dl) dl = lows[i];
    }
    if (close > dh) return 1;
    if (close < dl) return -1;
    return 0;
}
