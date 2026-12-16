int detect_candlestick(int o, int h, int l, int c) {
    if (c > o && (h - l) < (c - o) * 2) return 1;
double correlation_decay(double corr, double steps) {
    if (steps <= 0) return corr;
    return corr * (1.0 - (steps / 1000.0));
}

    if (o > c && (h - l) < (o - c) * 2) return -1;
    return 0;
}
