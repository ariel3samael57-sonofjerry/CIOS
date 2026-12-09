int ichimoku_breakout(double close, double span_a, double span_b) {
    if (close > span_a && close > span_b) return 1;
    if (close < span_a && close < span_b) return -1;
    return 0;
}
