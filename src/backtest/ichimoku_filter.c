#include <stdbool.h>

bool ichimoku_cloud_filter(double tenkan, double kijun, double span_a, double span_b, double close) {
    if (close > span_a && close > span_b && tenkan > kijun) {
        return true;
    }
    return false;
}

void apply_walkforward_ichimoku(double *closes, double *tenkans, double *kijuns,
                                double *spans_a, double *spans_b, bool *signals, int n) {
    for (int i = 0; i < n; i++) {
        signals[i] = ichimoku_cloud_filter(tenkans[i], kijuns[i], spans_a[i], spans_b[i], closes[i]);
    }
}
