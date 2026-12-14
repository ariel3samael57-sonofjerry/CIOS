#include <stdint.h>

static uint32_t xorshift32(uint32_t *s) {
    uint32_t x = *s;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    *s = x;
    return x;
}

int kraken_permutation_test(const int32_t *rets, int n, int iters, uint32_t seed) {
    if (n < 2 || iters < 1) return 0;
    int32_t orig = 0;
    for (int i = 0; i < n; i++) orig += rets[i];
    int better = 0;
    for (int k = 0; k < iters; k++) {
        int32_t sum = 0; uint32_t s = seed ^ k;
        for (int i = 0; i < n; i++) sum += (xorshift32(&s) & 1) ? rets[i] : -rets[i];
        if (sum >= orig) better++;
    }
    return (better * 1000) / iters;
}
