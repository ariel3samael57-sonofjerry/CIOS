int ichimoku_cloud_filter(double tenkan, double kijun, double span_a, double span_b, double close) {
    if (close > span_a && close > span_b && tenkan > kijun) return 1;
    if (close < span_a && close < span_b && tenkan < kijun) return -1;
    return 0;
}
