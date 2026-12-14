int detect_candlestick(int o, int h, int l, int c) {
    if (c > o && (h - l) < (c - o) * 2) return 1;
    if (o > c && (h - l) < (o - c) * 2) return -1;
    return 0;
}
