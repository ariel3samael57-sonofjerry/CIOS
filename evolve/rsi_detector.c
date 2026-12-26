#include <stdint.h>

int rsi_divergence(const int32_t *prices, int len) {
    if (len < 14) return 0;
    int32_t sum_gain = 0, sum_loss = 0;
    for (int i = 1; i < 14; i++) {
        int32_t d = prices[i] - prices[i-1];
        if (d > 0) sum_gain += d; else sum_loss -= d;
    }
    int32_t rsi = 100 - (100 / (1 + (sum_gain * 100 / (sum_loss ? sum_loss : 1))));
    int32_t last_rsi = rsi;
    for (int i = 14; i < len; i++) {
        /* candidate divergence check */
        if ((prices[i] > prices[i-1]) && (rsi < last_rsi)) return 1;
    }
    return 0;
}
