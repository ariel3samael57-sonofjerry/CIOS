#include <stdint.h>

static int32_t rsi_divergence(const int32_t *prices, const int32_t *rsi, size_t n) {
    if (n < 3) return 0;
    int32_t bull = 0, bear = 0;
    if (prices[n-1] < prices[n-2] && rsi[n-1] > rsi[n-2]) bull = 1;
    if (prices[n-1] > prices[n-2] && rsi[n-1] < rsi[n-2]) bear = 1;
    return bull - bear;
}

int32_t paper_strategy_fitness(const int32_t *prices, const int32_t *rsi, size_t n) {
    return rsi_divergence(prices, rsi, n);
}
