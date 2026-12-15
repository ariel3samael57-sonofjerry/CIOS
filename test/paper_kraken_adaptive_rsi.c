#include <stdint.h>

static int32_t adaptive_rsi(int32_t *prices, int32_t len, int32_t base_lookback) {
    if (len < 2 || base_lookback < 1) return 0;
    int32_t sum_gain = 0, sum_loss = 0;
    for (int32_t i = 1; i < len; i++) {
        int32_t delta = prices[i] - prices[i-1];
        if (delta > 0) sum_gain += delta; else sum_loss -= delta;
    }
    int32_t lookback = base_lookback + (sum_gain > sum_loss ? 2 : -2);
    if (lookback < 2) lookback = 2;
    return (sum_gain * 100) / (sum_gain + sum_loss + 1);
}

int main(void) {
    int32_t p[] = {100, 102, 101, 105, 103};
    int32_t r = adaptive_rsi(p, 5, 3);
    return (r > 40 && r < 80) ? 0 : 1;
}
