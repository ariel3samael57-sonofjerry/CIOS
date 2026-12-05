#include <stdint.h>

int32_t rsi_divergence_detect(const int32_t *prices, const int32_t *rsi,
                              uint32_t len) {
    if (len < 3) return 0;
    for (uint32_t i = 2; i < len; ++i) {
        if (prices[i] > prices[i-1] && prices[i-1] > prices[i-2] &&
            rsi[i] < rsi[i-1] && rsi[i-1] < rsi[i-2]) return 1;
        if (prices[i] < prices[i-1] && prices[i-1] < prices[i-2] &&
            rsi[i] > rsi[i-1] && rsi[i-1] > rsi[i-2]) return -1;
    }
    return 0;
}
