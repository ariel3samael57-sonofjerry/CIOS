#include <math.h>

static inline double avg(double a, double b) { return (a + b) * 0.5; }

void ichimoku_components(double *tenkan, double *kijun,
                         double *span_a, double *span_b,
                         double high9, double low9,
                         double high26, double low26,
                         double high52, double low52) {
    *tenkan = avg(high9, low9);
    *kijun = avg(high26, low26);
    *span_a = avg(*tenkan, *kijun);
    *span_b = avg(high52, low52);
}
#include "paper-evolve.h"

static inline int ichimoku_cloud_filter(int32_t tenkan, int32_t kijun, int32_t span_a, int32_t span_b, int32_t close) {
    if (tenkan > kijun && close > span_a && close > span_b) return 1;
    if (tenkan < kijun && close < span_a && close < span_b) return -1;
    return 0;
}

int ichimoku_regime(double *high, double *low, double *close, int n) {
    if (n < 52) return 0;
    double tenkan = (high[n-9] + low[n-9]) / 2;
    double kijun = (high[n-26] + low[n-26]) / 2;
    double span_a = (tenkan + kijun) / 2;
    double span_b = (high[n-52] + low[n-52]) / 2;
    if (close[n-1] > span_a && close[n-1] > span_b) return 1;
    if (close[n-1] < span_a && close[n-1] < span_b) return -1;
    return 0;
}
