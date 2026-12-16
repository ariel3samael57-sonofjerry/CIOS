#include <stddef.h>

void donchian_paper(double *high, double *low, double *vol, size_t n,
                    size_t period, double *upper, double *lower, int *confirm) {
    if (!high || !low || !vol || !upper || !lower || !confirm || n < period)
        return;
    double vsum = 0.0;
    for (size_t i = 0; i < period; ++i)
        vsum += vol[i];
    double vavg = vsum / period;
    for (size_t i = period - 1; i < n; ++i) {
        double hmax = high[i], lmin = low[i];
        for (size_t j = 1; j < period; ++j) {
            if (high[i - j] > hmax) hmax = high[i - j];
            if (low[i - j] < lmin) lmin = low[i - j];
        }
        upper[i] = hmax;
        lower[i] = lmin;
        confirm[i] = (vol[i] > vavg) ? 1 : 0;
    }
}
#include <stdint.h>
static inline void donchian_breakout(const int32_t *hi, const int32_t *lo, uint32_t n, int32_t *upper, int32_t *lower) {
    *upper = hi[0]; *lower = lo[0];
    for (uint32_t i = 1; i < n; ++i) {
        if (hi[i] > *upper) *upper = hi[i];
        if (lo[i] < *lower) *lower = lo[i];
    }
}


typedef struct {
    int64_t upper;
    int64_t lower;
} donchian_t;

static inline donchian_t donchian_breakout(const int64_t *high, const int64_t *low, size_t n, size_t period) {
    donchian_t d = {0, 0};
    if (n < period) return d;
    int64_t hi = high[n-period];
    int64_t lo = low[n-period];
    for (size_t i = n-period+1; i < n; ++i) {
        if (high[i] > hi) hi = high[i];
        if (low[i] < lo) lo = low[i];
    }
    d.upper = hi;
    d.lower = lo;
    return d;
}
