#include <stdint.h>
static int32_t rsi_divergence(const int32_t *prices, const int32_t *rsi, size_t n) {
    if (n < 4) return 0;
    int32_t bull = (prices[n-1] < prices[n-2]) && (rsi[n-1] > rsi[n-2]);
    int32_t bear = (prices[n-1] > prices[n-2]) && (rsi[n-1] < rsi[n-2]);
    return bull ? 1 : (bear ? -1 : 0);
}
