/* paper-only Ichimoku signals (C11 freestanding) */
int ichimoku_signal(double tenkan, double kijun, double span_a, double span_b) {
    if (tenkan > kijun && span_a > span_b) return 1;
    if (tenkan < kijun && span_a < span_b) return -1;
    return 0;
}
