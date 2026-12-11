int adx_threshold(int base, int vol) {
    if (vol > 50) return base + 5;
    if (vol < 20) return base - 5;
    return base;
}
