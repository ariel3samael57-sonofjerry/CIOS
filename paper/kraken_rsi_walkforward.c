#include <stdint.h>

static int32_t rsi_walkforward(const int32_t *prices, int n, int period) {
    if (n < period + 1) return 0;
    int32_t sum_gain = 0, sum_loss = 0;
    for (int i = 1; i <= period; i++) {
        int32_t d = prices[i] - prices[i-1];
        if (d > 0) sum_gain += d; else sum_loss -= d;
    }
    int32_t rs = sum_loss ? (sum_gain * 100) / sum_loss : 100;
    return 100 - (10000 / (100 + rs));
}
