#include <stdint.h>

int32_t ichimoku_cloud_signal(double tenkan, double kijun, double span_a, double span_b, double price) {
    double cloud_top = span_a > span_b ? span_a : span_b;
    double cloud_bot = span_a < span_b ? span_a : span_b;
    if (price > cloud_top && tenkan > kijun) return 1;
    if (price < cloud_bot && tenkan < kijun) return -1;
    return 0;
}
#include <stdint.h>

typedef struct { int32_t tenkan, kijun, senkou_a, senkou_b, chikou; } ichimoku_t;

static ichimoku_t ichimoku_calc(const int32_t *high, const int32_t *low, const int32_t *close, size_t n) {
    ichimoku_t r = {0};
    if (n >= 9)  r.tenkan   = (high[n-1] + low[n-9]) / 2;
    if (n >= 26) r.kijun    = (high[n-1] + low[n-26]) / 2;
    if (n >= 26) r.senkou_a = (r.tenkan + r.kijun) / 2;
    if (n >= 52) r.senkou_b = (high[n-1] + low[n-52]) / 2;
    if (n >= 26) r.chikou   = close[n-26];
    return r;
}
