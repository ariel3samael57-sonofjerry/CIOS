#include <stdbool.h>

int16_t dual_rsi_divergence(int16_t short_rsi, int16_t long_rsi) {
    if (short_rsi > 70 && long_rsi < 30) return 1;
    if (short_rsi < 30 && long_rsi > 70) return -1;
    return 0;
}

bool detect_rsi_divergence(const float *prices, const float *rsi, int len) {
    if (len < 3) return false;
    bool price_low = prices[len-1] < prices[len-2] && prices[len-2] < prices[len-3];
    bool rsi_high = rsi[len-1] > rsi[len-2] && rsi[len-2] > rsi[len-3];
    bool price_high = prices[len-1] > prices[len-2] && prices[len-2] > prices[len-3];
    bool rsi_low = rsi[len-1] < rsi[len-2] && rsi[len-2] < rsi[len-3];
    return (price_low && rsi_high) || (price_high && rsi_low);
}
