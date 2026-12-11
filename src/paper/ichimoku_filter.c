int ichimoku_paper_filter(double price, double span_a, double span_b) {
    double cloud_top = span_a > span_b ? span_a : span_b;
    double cloud_bot = span_a < span_b ? span_a : span_b;
    if (price > cloud_top) return 1;
    if (price < cloud_bot) return -1;
    return 0;
}
