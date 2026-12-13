#include <stdint.h>

/* paper-only RSI divergence filter */
int evolve_rsi_divergence(const int32_t *prices, int len, int period) {
    if (len < period + 2) return 0;
    int32_t sum_gain = 0, sum_loss = 0;
    for (int i = 1; i < period; i++) {
        int32_t d = prices[i] - prices[i-1];
        if (d > 0) sum_gain += d; else sum_loss -= d;
    }
    int32_t rsi = 100 * sum_gain / (sum_gain + sum_loss + 1);
    /* detect simple bearish divergence stub */
    if (prices[len-1] > prices[len-2] && rsi < 50) return 1;
    return 0;
}
