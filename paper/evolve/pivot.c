#include <stdint.h>

static inline int32_t pivot_reversal(const int32_t *ohlc, size_t n) {
    if (n < 5) return 0;
    int32_t p = (ohlc[n-3] + ohlc[n-2] + ohlc[n-1]) / 3;
    if (ohlc[n-5] > p && ohlc[n-1] < p) return -1;
    if (ohlc[n-5] < p && ohlc[n-1] > p) return 1;
    return 0;
}
