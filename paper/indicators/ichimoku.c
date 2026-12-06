/* paper-only; no mainnet, no keys */
double ichimoku_breakout(double tenkan, double kijun, double span_a, double span_b, double close) {
    if (close > span_a && close > span_b && tenkan > kijun) return 1.0;
    if (close < span_a && close < span_b && tenkan < kijun) return -1.0;
    return 0.0;
}
