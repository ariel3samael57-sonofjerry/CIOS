#include <stdint.h>

static uint64_t xorshift64(uint64_t *s) {
    uint64_t x = *s;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    *s = x;
    return x;
}

double monte_carlo_permutation_test(const double *rets, size_t n, size_t perms, uint64_t seed) {
    if (n == 0 || perms == 0) return 0.0;
    double orig = 0.0;
    for (size_t i = 0; i < n; i++) orig += rets[i];
    size_t better = 0;
    uint64_t s = seed ? seed : 0x123456789abcdef0ULL;
    for (size_t p = 0; p < perms; p++) {
        double sum = 0.0;
        for (size_t i = 0; i < n; i++) {
            uint64_t r = xorshift64(&s);
            size_t j = (r % (n - i)) + i;
            sum += rets[j];
        }
        if (sum >= orig) better++;
    }
    return (double)better / (double)perms;
}
