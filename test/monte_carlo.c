#include <stdint.h>

static uint64_t permute(uint64_t x, uint64_t seed) {
    return (x * 6364136223846793005ULL + seed) ^ (seed >> 32);
}

int monte_carlo_permutation_test(const uint64_t *returns, int n, int trials, double *pval) {
    if (n < 2 || trials < 1) return -1;
    uint64_t orig = 0;
    for (int i = 0; i < n; i++) orig += returns[i];
    int better = 0;
    for (int t = 0; t < trials; t++) {
        uint64_t s = (uint64_t)t + 1;
        uint64_t sum = 0;
        for (int i = 0; i < n; i++) sum += permute(returns[i], s + i);
        if (sum >= orig) better++;
    }
    *pval = (double)better / trials;
    return 0;
}
#include <stdint.h>

static uint32_t xorshift32(uint32_t *s) {
    uint32_t x = *s;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    *s = x;
    return x;
}

int monte_carlo_paper_portfolio(uint32_t *seed, int trials) {
    int passes = 0;
    for (int i = 0; i < trials; i++) {
        uint32_t r = xorshift32(seed) & 0xffff;
        if (r < 0x8000) passes++;
    }
    return passes;
}
