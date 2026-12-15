#include <stdbool.h>

static inline int32_t cci_filter(const int32_t *tp, int32_t n, int32_t period) {
    if (n < period) return 0;
    int64_t sum = 0;
    for (int32_t i = n - period; i < n; i++) sum += tp[i];
    int32_t sma = sum / period;
    int64_t dev = 0;
    for (int32_t i = n - period; i < n; i++) {
        int32_t d = tp[i] - sma;
        dev += (d < 0 ? -d : d);
    }
    int32_t md = dev / period;
    return (tp[n-1] - sma) * 1000 / (15 * md + 1);
}

bool cci_mean_reversion(double tp, double sma, double md, double thresh) {
    if (md <= 0.0) return false;
    double cci = (tp - sma) / (0.015 * md);
    return (cci < -thresh) || (cci > thresh);
}
