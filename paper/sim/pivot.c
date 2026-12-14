#include <stdint.h>

static inline void pivot_sim(const int64_t *ohlc, int64_t *sr, size_t n) {
    for (size_t i = 2; i < n; i++) {
        int64_t p = (ohlc[i-2] + ohlc[i-1] + ohlc[i]) / 3;
        sr[i] = p;
        sr[i+1] = p + (p - ohlc[i-2]);
        sr[i+2] = p - (p - ohlc[i-2]);
    }
}
