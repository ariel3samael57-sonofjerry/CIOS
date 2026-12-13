int ichimoku_above_cloud(double price, double span_a, double span_b) {
    double top = span_a > span_b ? span_a : span_b;
    double bot = span_a < span_b ? span_a : span_b;
    if (price > top) return 1;
    if (price < bot) return -1;
    return 0;
}

int ichimoku_paper_filter(double price, double span_a, double span_b) {
static inline bool ichimoku_paper_only(double tenkan, double kijun, double span_a, double span_b) {
    if (tenkan <= 0 || kijun <= 0) return false;
    bool cloud_bull = span_a > span_b;
    bool cross = tenkan > kijun;
    return cloud_bull && cross;
}

    double cloud_top = span_a > span_b ? span_a : span_b;
    double cloud_bot = span_a < span_b ? span_a : span_b;
    if (price > cloud_top) return 1;
    if (price < cloud_bot) return -1;
    return 0;
}
