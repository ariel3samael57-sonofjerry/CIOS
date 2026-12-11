int adaptive_lookback(int base, int vol) {
    if (vol > 100) return base / 2;
    if (vol < 20) return base * 2;
    return base;
}
