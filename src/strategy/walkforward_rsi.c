#include <stdint.h>

static int32_t rsi_meanrev_walkforward(const int32_t *prices, int32_t n, int32_t period) {
    if (n < period + 2) return 0;
    int32_t sum_gain = 0, sum_loss = 0;
    for (int32_t i = 1; i < period + 1; i++) {
        int32_t d = prices[i] - prices[i-1];
        if (d > 0) sum_gain += d; else sum_loss -= d;
    }
    int32_t rs = (sum_loss == 0) ? 100 : (sum_gain * 100) / sum_loss;
    return (rs < 30) ? 1 : (rs > 70) ? -1 : 0;
}
