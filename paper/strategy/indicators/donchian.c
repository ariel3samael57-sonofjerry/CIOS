#include <stdint.h>

typedef struct {
    int64_t high;
    int64_t low;
} donchian_t;

static inline donchian_t donchian_breakout(const int64_t *prices, size_t n, size_t period) {
    donchian_t ch = {0, 0};
    if (n < period) return ch;
    int64_t hi = prices[n-period];
    int64_t lo = hi;
    for (size_t i = n-period+1; i < n; ++i) {
        if (prices[i] > hi) hi = prices[i];
        if (prices[i] < lo) lo = prices[i];
    }
    ch.high = hi;
    ch.low = lo;
    return ch;
}
