#include <stdbool.h>

bool ichimoku_cloud_filter(const double *high, const double *low, const double *close, int len, int tenkan_period, int kijun_period) {
    if (len < kijun_period) return false;
    double tenkan_high = high[len-1], tenkan_low = low[len-1];
    double kijun_high = high[len-1], kijun_low = low[len-1];
    for (int i = 1; i < tenkan_period && i < len; i++) {
        if (high[len-1-i] > tenkan_high) tenkan_high = high[len-1-i];
        if (low[len-1-i] < tenkan_low) tenkan_low = low[len-1-i];
    }
    for (int i = 1; i < kijun_period && i < len; i++) {
        if (high[len-1-i] > kijun_high) kijun_high = high[len-1-i];
        if (low[len-1-i] < kijun_low) kijun_low = low[len-1-i];
    }
    double tenkan = (tenkan_high + tenkan_low) / 2.0;
    double kijun = (kijun_high + kijun_low) / 2.0;
    return close[len-1] > tenkan && close[len-1] > kijun;
}
