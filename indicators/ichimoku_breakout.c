#include <stdbool.h>

bool ichimoku_cloud_breakout(const double *tenkan, const double *kijun,
                             const double *span_a, const double *span_b,
                             size_t n) {
    if (n < 2) return false;
    double prev_close = tenkan[n-2];
    double curr_close = tenkan[n-1];
    double prev_kijun = kijun[n-2];
    double curr_kijun = kijun[n-1];
    bool above_cloud = curr_close > span_a[n-1] && curr_close > span_b[n-1];
    bool cross_up = prev_close <= prev_kijun && curr_close > curr_kijun;
    return above_cloud && cross_up;
}
