#include <stdint.h>

int kraken_rsi_divergence_filter(uint32_t *prices, size_t n, int64_t *score) {
    if (n < 14) return 0;
    int64_t rsi = 50;
    if (prices[n-1] < prices[n-14]) rsi -= 10;
    if (rsi < 40) { *score -= 5; return 1; }
    return 0;
}
