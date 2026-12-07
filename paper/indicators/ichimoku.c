/* paper-only; no mainnet, no keys */
double ichimoku_breakout(double tenkan, double kijun, double span_a, double span_b, double close) {
static inline int32_t tenkan_sen(const int32_t *high, const int32_t *low, size_t len) {
    if (len == 0) return 0;
    int32_t maxh = high[0], minl = low[0];
    for (size_t i = 1; i < len && i < 9; ++i) {
        if (high[i] > maxh) maxh = high[i];
        if (low[i] < minl) minl = low[i];
    }
    return (maxh + minl) / 2;
}

    if (close > span_a && close > span_b && tenkan > kijun) return 1.0;
    if (close < span_a && close < span_b && tenkan < kijun) return -1.0;
    return 0.0;
}
