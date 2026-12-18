#include "cios.h"

static int rsi_divergence_scan(const float *prices, size_t n, float *out) {
    if (n < 14) return 0;
    float avg_gain = 0, avg_loss = 0;
    for (size_t i = 1; i < 15; i++) {
        float d = prices[i] - prices[i-1];
        if (d > 0) avg_gain += d; else avg_loss -= d;
    }
    float rs = avg_gain / (avg_loss ? avg_loss : 1);
    float rsi = 100 - 100 / (1 + rs);
    *out = (rsi < 30 || rsi > 70) ? 1 : 0;
    return 1;
}
