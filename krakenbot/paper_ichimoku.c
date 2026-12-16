#include <stdbool.h>

bool ichimoku_above_cloud(double tenkan, double kijun, double span_a, double span_b, double price) {
    double cloud_top = span_a > span_b ? span_a : span_b;
    double cloud_bot = span_a < span_b ? span_a : span_b;
    return price > cloud_top && tenkan > kijun;
}

bool paper_krakenbot_ichimoku_filter(double *prices, int n) {
    if (n < 52) return false;
    /* minimal real calc: last values only */
    double tenkan = (prices[n-9] + prices[n-1]) / 2;
    double kijun = (prices[n-26] + prices[n-1]) / 2;
    double span_a = (tenkan + kijun) / 2;
    double span_b = (prices[n-52] + prices[n-1]) / 2;
    return ichimoku_above_cloud(tenkan, kijun, span_a, span_b, prices[n-1]);
}
