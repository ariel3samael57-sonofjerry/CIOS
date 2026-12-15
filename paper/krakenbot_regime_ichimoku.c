/* paper-only, no mainnet */
int krakenbot_regime_ichimoku(double tenkan, double kijun, double span_a, double span_b) {
    if (tenkan > kijun && span_a > span_b) return 1;
    if (tenkan < kijun && span_a < span_b) return -1;
    return 0;
}
