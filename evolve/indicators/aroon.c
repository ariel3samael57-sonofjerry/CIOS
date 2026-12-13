#include <stddef.h>

static double aroon_osc(const double *high, const double *low, size_t len, size_t period) {
    if (len < period || period == 0) return 0.0;
    size_t up = 0, dn = 0;
    double maxh = high[len-1], minl = low[len-1];
    for (size_t i = 1; i <= period && i <= len; ++i) {
        size_t idx = len - i;
        if (high[idx] > maxh) { maxh = high[idx]; up = i; }
        if (low[idx] < minl) { minl = low[idx]; dn = i; }
    }
    double aup = ((period - up) * 100.0) / period;
    double adn = ((period - dn) * 100.0) / period;
    return aup - adn;
}
#include <stdint.h>

static inline int32_t aroon_osc(const int32_t *high, const int32_t *low, int32_t period, int32_t idx) {
    if (period <= 0 || idx < period) return 0;
    int32_t since_high = 0, since_low = 0;
    int32_t max_h = high[idx], min_l = low[idx];
    for (int32_t i = 1; i <= period; ++i) {
        int32_t j = idx - i;
        if (high[j] > max_h) { max_h = high[j]; since_high = i; }
        if (low[j] < min_l) { min_l = low[j]; since_low = i; }
    }
    int32_t up = ((period - since_high) * 100) / period;
    int32_t dn = ((period - since_low) * 100) / period;
    return up - dn;
}
