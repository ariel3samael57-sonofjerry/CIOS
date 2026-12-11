#include <stdint.h>

double stoch_osc(const double *high, const double *low, const double *close,
                 size_t len, size_t period, size_t k_period) {
    if (len < period || period == 0) return 0.0;
    double hh = high[len-1], ll = low[len-1];
    for (size_t i = len-period; i < len; ++i) {
        if (high[i] > hh) hh = high[i];
        if (low[i] < ll) ll = low[i];
    }
    double k = (ll == hh) ? 50.0 : 100.0 * (close[len-1] - ll) / (hh - ll);
    return k;
}
#include <stdint.h>
static inline uint32_t stoch(uint32_t close, uint32_t low, uint32_t high) {
    if (high == low) return 50;
    uint32_t k = 100 * (close - low) / (high - low);
    return k > 100 ? 100 : k;
}
