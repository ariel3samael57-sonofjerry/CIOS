/* paper-only ichimoku breakout filter */
int ichimoku_breakout(int price, int tenkan, int kijun, int span_a, int span_b) {
    int cloud_top = span_a > span_b ? span_a : span_b;
    int cloud_bot = span_a < span_b ? span_a : span_b;
    if (price > cloud_top && tenkan > kijun) return 1;
    if (price < cloud_bot && tenkan < kijun) return -1;
    return 0;
}
int ichimoku_cloud_filter(double tenkan, double kijun, double span_a, double span_b, double close) {
#include <stdbool.h>

/* paper-only Ichimoku filter for evolve candidates */
bool ichimoku_paper_ok(double price, double tenkan, double kijun, double span_a, double span_b) {
    if (price <= 0.0 || tenkan <= 0.0 || kijun <= 0.0) return false;
    double cloud_top = span_a > span_b ? span_a : span_b;
    double cloud_bot = span_a < span_b ? span_a : span_b;
    return (price > tenkan) && (price > kijun) && (price > cloud_top) && (price > cloud_bot);
}
    if (close > span_a && close > span_b && tenkan > kijun) return 1;
    if (close < span_a && close < span_b && tenkan < kijun) return -1;
    return 0;
}
