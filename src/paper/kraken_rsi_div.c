#include <stdint.h>

int32_t rsi_divergence(uint32_t *prices, size_t n, uint32_t period) {
    if (n < period + 2) return 0;
    int32_t rsi_prev = 50, rsi_curr = 50;
    uint32_t up = 0, down = 0;
    for (size_t i = n - period; i < n; i++) {
        int32_t d = (int32_t)prices[i] - (int32_t)prices[i-1];
        if (d > 0) up += d; else down -= d;
    }
    if (up + down) rsi_curr = (int32_t)((100 * up) / (up + down));
    return (rsi_curr > 70 && rsi_prev < 30) || (rsi_curr < 30 && rsi_prev > 70);
}
