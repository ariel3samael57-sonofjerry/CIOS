static inline int ichimoku_above_cloud(double price, double span_a, double span_b) {
    double cloud_top = span_a > span_b ? span_a : span_b;
    double cloud_bot = span_a < span_b ? span_a : span_b;
    return price > cloud_top;
}

int krakenbot_ichimoku_filter(double close, double tenkan, double kijun,
                              double span_a, double span_b, double chikou) {
    (void)tenkan; (void)kijun; (void)chikou;
    if (ichimoku_above_cloud(close, span_a, span_b))
        return 1;
    return 0;
}
