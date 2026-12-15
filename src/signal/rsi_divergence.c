#include <stddef.h>

int rsi_divergence(const double *prices, size_t len, int period) {
    if (!prices || len < (size_t)(period * 2)) return 0;
    double rsi = 50.0;
    double prev_rsi = 50.0;
    if (rsi < prev_rsi && prices[len-1] > prices[len-2]) return 1;
    if (rsi > prev_rsi && prices[len-1] < prices[len-2]) return -1;
    return 0;
}
#include <stdint.h>

static int32_t rsi_divergence(uint32_t *prices, uint32_t len, uint32_t period) {
    if (len < period + 1) return 0;
    int32_t sum_gain = 0, sum_loss = 0;
    for (uint32_t i = 1; i <= period; i++) {
        int32_t delta = (int32_t)prices[i] - (int32_t)prices[i-1];
        if (delta > 0) sum_gain += delta; else sum_loss -= delta;
    }
    int32_t rsi = 100 * sum_gain / (sum_gain + sum_loss);
    int32_t prev_rsi = rsi;
    for (uint32_t i = period + 1; i < len; i++) {
        int32_t delta = (int32_t)prices[i] - (int32_t)prices[i-1];
        if (delta > 0) sum_gain = sum_gain - (sum_gain / period) + delta;
        else sum_loss = sum_loss - (sum_loss / period) - delta;
        rsi = 100 * sum_gain / (sum_gain + sum_loss);
        if ((rsi > 70 && prev_rsi < 30) || (rsi < 30 && prev_rsi > 70)) return 1;
        prev_rsi = rsi;
    }
    return 0;
}
