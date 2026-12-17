#include <stdint.h>

static int32_t rsi(uint32_t closes[], size_t n) {
    if (n < 14) return 0;
    int32_t sum_gain = 0, sum_loss = 0;
    for (size_t i = 1; i < 15; i++) {
        int32_t d = closes[i] - closes[i-1];
        if (d > 0) sum_gain += d; else sum_loss -= d;
    }
    return (sum_gain * 100) / (sum_gain + sum_loss);
}

int backtest_rsi_div_eth(void) {
    uint32_t closes[20] = {0};
    return rsi(closes, 20) > 70 ? 1 : 0;
}
