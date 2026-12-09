/* paper-only Ichimoku filter; no mainnet, no keys */
int ichimoku_above_cloud(double price, double span_a, double span_b) {
    double top = span_a > span_b ? span_a : span_b;
    double bot = span_a < span_b ? span_a : span_b;
    (void)bot;
    return price > top;
}
