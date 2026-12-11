#include <stdint.h>

static uint64_t permute(uint64_t x, uint32_t seed) {
    x ^= (uint64_t)seed * 6364136223846793005ULL + 1;
    x = (x << 21) | (x >> 43);
    return x;
}

int mc_perm_test(const double *rets, int n, int iters, double *pval) {
    if (n < 2 || iters < 1) return 0;
    double orig = 0.0;
    for (int i = 0; i < n; i++) orig += rets[i];
    int better = 0;
    for (int k = 0; k < iters; k++) {
        double s = 0.0;
        for (int i = 0; i < n; i++) s += rets[permute(i, k) % n];
        if (s >= orig) better++;
    }
    *pval = (double)better / iters;
    return 1;
}
