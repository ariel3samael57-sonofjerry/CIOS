#include <stdint.h>

static uint64_t permute_returns(uint64_t *rets, size_t n, uint32_t seed) {
    uint64_t sum = 0;
    for (size_t i = 0; i < n; i++) {
        size_t j = (seed + i) % n;
        sum += rets[j];
        seed = (seed * 1103515245 + 12345) & 0xffffffff;
    }
    return sum;
}

int krakenbot_monte_carlo(uint64_t *rets, size_t n, uint32_t iters) {
    if (!rets || n == 0 || iters == 0) return -1;
    uint64_t orig = permute_returns(rets, n, 0);
    uint32_t better = 0;
    for (uint32_t i = 1; i < iters; i++)
        if (permute_returns(rets, n, i) > orig) better++;
    return (better * 1000) / iters;
}
