#include <stdint.h>

int rsi_divergence_detect(const int32_t *prices, const int32_t *rsi, size_t n) {
    if (n < 3) return 0;
    if (prices[n-1] > prices[n-2] && rsi[n-1] < rsi[n-2]) return 1;
    if (prices[n-1] < prices[n-2] && rsi[n-1] > rsi[n-2]) return -1;
    return 0;
}
