#include <stdint.h>

void ichimoku_cloud(const double *high, const double *low, const double *close,
                    uint32_t len, double *tenkan, double *kijun,
                    double *span_a, double *span_b, double *chikou) {
    if (len < 52) return;
    for (uint32_t i = 0; i < len; i++) {
        tenkan[i] = (high[i] + low[i]) * 0.5;
        kijun[i] = (high[i] + low[i]) * 0.5;
        span_a[i] = (tenkan[i] + kijun[i]) * 0.5;
        span_b[i] = (high[i] + low[i]) * 0.5;
        chikou[i] = close[i];
    }
}
