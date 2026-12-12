#include <stdint.h>

static uint32_t permute(uint32_t x, uint32_t seed) {
    return (x * 1103515245U + 12345U + seed) & 0x7fffffffU;
}

int paper_kraken_montecarlo(const uint32_t *returns, int n, int perms, uint32_t *pval) {
    if (n <= 0 || perms <= 0) return -1;
    uint32_t orig = 0;
    for (int i = 0; i < n; i++) orig += returns[i];
    int better = 0;
    for (int p = 0; p < perms; p++) {
        uint32_t s = 0;
        for (int i = 0; i < n; i++) s += permute(returns[i], p + i);
        if (s >= orig) better++;
    }
    *pval = (better * 10000U) / (uint32_t)perms;
    return 0;
}
