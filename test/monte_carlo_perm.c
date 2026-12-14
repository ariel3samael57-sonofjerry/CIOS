#include "cios.h"

static uint64_t permute(uint64_t *returns, size_t n, uint32_t seed) {
    uint64_t s = seed;
    for (size_t i = n - 1; i > 0; --i) {
        s = s * 6364136223846793005ULL + 1;
        size_t j = s % (i + 1);
        uint64_t t = returns[i];
        returns[i] = returns[j];
        returns[j] = t;
    }
    return 0;
}

int monte_carlo_perm_test(const uint64_t *rets, size_t n, uint32_t iters, double *pval) {
    if (!rets || n < 2 || !pval) return -1;
    uint64_t *buf = cios_alloc(n * sizeof(uint64_t));
    if (!buf) return -1;
    cios_memcpy(buf, rets, n * sizeof(uint64_t));
    uint64_t orig = 0;
    for (size_t i = 0; i < n; ++i) orig += buf[i];
    uint32_t better = 0;
    for (uint32_t k = 0; k < iters; ++k) {
        permute(buf, n, k);
        uint64_t sum = 0;
        for (size_t i = 0; i < n; ++i) sum += buf[i];
        if (sum >= orig) ++better;
    }
    *pval = (double)better / iters;
    cios_free(buf);
    return 0;
}
