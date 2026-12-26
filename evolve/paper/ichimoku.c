/* Ichimoku cloud filter candidate */
int ichimoku_cloud_filter(void) {
bool paper_ichimoku_crossover(double tenkan, double kijun, double close,
                              double span_a, double span_b) {
    if (tenkan > kijun && close > span_a && close > span_b) return true;
    if (tenkan < kijun && close < span_a && close < span_b) return true;
    return false;
}

	return 0;
}
