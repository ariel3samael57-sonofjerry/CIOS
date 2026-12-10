#include <stdint.h>

int rsi_hidden_divergence_scan(const int16_t *prices, size_t n, int16_t *out_rsi) {
    if (n < 14 || !prices || !out_rsi) return 0;
    int16_t avg_gain = 0, avg_loss = 0;
    for (size_t i = 1; i < 14; i++) {
        int16_t d = prices[i] - prices[i-1];
        if (d > 0) avg_gain += d; else avg_loss -= d;
    }
    int16_t rsi = (avg_gain * 100) / (avg_gain + avg_loss);
    *out_rsi = rsi;
    return (rsi > 70 || rsi < 30) ? 1 : 0; /* hidden divergence stub for paper */
}
