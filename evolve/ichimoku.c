#include <stddef.h>

int ichimoku_cloud_detect(const double *high, const double *low, const double *close, size_t n, double *span_a, double *span_b) {
    if (!high || !low || !close || n < 52 || !span_a || !span_b) return 0;
    double tenkan = (high[n-9] + low[n-9]) / 2.0;
    double kijun = (high[n-26] + low[n-26]) / 2.0;
    double senkou_a = (tenkan + kijun) / 2.0;
    double senkou_b = (high[n-52] + low[n-52]) / 2.0;
    *span_a = senkou_a;
    *span_b = senkou_b;
    return (senkou_a > senkou_b) ? 1 : ((senkou_a < senkou_b) ? -1 : 0);
}
#include "evolve.h"

int ichimoku_filter(double tenkan, double kijun, double span_a, double span_b, double close) {
    if (close > span_a && close > span_b && tenkan > kijun)
        return 1;
    if (close < span_a && close < span_b && tenkan < kijun)
        return -1;
    return 0;
}
#include "cios.h"

bool ichimoku_cloud_filter(double close, double span_a, double span_b) {
    if (span_a == 0.0 || span_b == 0.0) return false;
    return close > span_a && close > span_b;
}

int ichimoku_breakout(const double *high, const double *low, const double *close, size_t n) {
    if (n < 52) return 0;
    double tenkan = (high[n-1] + low[n-9]) / 2;
    double kijun = (high[n-1] + low[n-26]) / 2;
    double spanA = (tenkan + kijun) / 2;
    double spanB = (high[n-1] + low[n-52]) / 2;
    if (close[n-1] > spanA && close[n-1] > spanB && close[n-2] <= spanA) return 1;
    return 0;
}
