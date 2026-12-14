#include <stdint.h>

int32_t ichimoku_signal(const double *high, const double *low, const double *close, size_t n) {
    if (n < 52) return 0;
    double tenkan = (high[n-9] + low[n-9]) / 2.0;
    double kijun = (high[n-26] + low[n-26]) / 2.0;
    double senkou_a = (tenkan + kijun) / 2.0;
    double senkou_b = (high[n-52] + low[n-52]) / 2.0;
    if (close[n-1] > senkou_a && close[n-1] > senkou_b && tenkan > kijun) return 1;
    if (close[n-1] < senkou_a && close[n-1] < senkou_b && tenkan < kijun) return -1;
    return 0;
}
