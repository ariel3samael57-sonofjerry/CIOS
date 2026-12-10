#include <stdint.h>

static inline int stoch_cross(uint64_t k, uint64_t d) {
    static uint64_t prev_k;
    int cross = (prev_k <= d && k > d) || (prev_k >= d && k < d);
    prev_k = k;
    return cross;
}

static inline int32_t stoch_cross(const int32_t *hi, const int32_t *lo, const int32_t *cl, size_t n, size_t k) {
    if (n < k) return 0;
    int32_t h = hi[0], l = lo[0], c = cl[0];
    for (size_t i = 1; i < k; ++i) {
        if (hi[i] > h) h = hi[i];
        if (lo[i] < l) l = lo[i];
    }
    int32_t num = c - l;
    int32_t den = h - l;
    return (den == 0) ? 0 : (num * 10000) / den;
}
