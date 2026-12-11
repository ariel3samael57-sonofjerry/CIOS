#include <stdint.h>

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
