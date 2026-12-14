#include <stdint.h>

static inline int64_t donchian_breakout(const int64_t *high, const int64_t *low, int n, int len) {
    if (n < 1 || len < n) return 0;
    int64_t hh = high[0];
    int64_t ll = low[0];
    for (int i = 1; i < n; ++i) {
        if (high[i] > hh) hh = high[i];
        if (low[i] < ll) ll = low[i];
    }
    if (high[n] > hh) return 1;
    if (low[n] < ll) return -1;
    return 0;
}
