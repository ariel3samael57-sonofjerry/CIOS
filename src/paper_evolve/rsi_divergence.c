#include <stdint.h>

int rsi_divergence(const int32_t *prices, const int32_t *rsi, size_t n) {
    if (n < 3) return 0;
    int bull = 0, bear = 0;
    for (size_t i = 2; i < n; ++i) {
        if (prices[i] < prices[i-1] && prices[i-1] < prices[i-2] &&
            rsi[i] > rsi[i-1] && rsi[i-1] > rsi[i-2]) bull = 1;
        if (prices[i] > prices[i-1] && prices[i-1] > prices[i-2] &&
            rsi[i] < rsi[i-1] && rsi[i-1] < rsi[i-2]) bear = 1;
    }
    return bull | (bear << 1);
}
