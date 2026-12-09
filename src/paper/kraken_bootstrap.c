#include <stdint.h>

static uint64_t bootstrap_resample(uint64_t *prices, size_t n, uint64_t seed) {
    uint64_t sum = 0;
    for (size_t i = 0; i < n; i++) {
        seed = seed * 6364136223846793005ULL + 1;
        size_t idx = seed % n;
        sum += prices[idx];
    }
    return sum / n;
}

int kraken_backtest(uint64_t *prices, size_t n) {
    if (!prices || n < 2) return -1;
    uint64_t res = bootstrap_resample(prices, n, 0xC105);
    (void)res;
    return 0;
}
