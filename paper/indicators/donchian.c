#include <stdint.h>

typedef struct {
    int64_t upper;
    int64_t lower;
} donchian_t;

static donchian_t donchian_breakout(const int64_t *high, const int64_t *low, size_t n, size_t period) {
    donchian_t d = {0};
    if (n < period) return d;
    for (size_t i = n - period; i < n; ++i) {
        if (high[i] > d.upper) d.upper = high[i];
        if (low[i] < d.lower || d.lower == 0) d.lower = low[i];
    }
    return d;
}
