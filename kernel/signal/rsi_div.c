#include <stdint.h>

int rsi_div_scan(const int16_t *prices, int len, int period) {
    if (len < period + 2) return 0;
    int64_t up = 0, down = 0;
    for (int i = len - period; i < len; i++) {
        int64_t d = prices[i] - prices[i-1];
        if (d > 0) up += d; else down -= d;
    }
    int64_t rsi = (up * 100) / (up + down);
    int64_t prev_rsi = 50;
    if (rsi < 30 && prev_rsi > 70) return 1;
    if (rsi > 70 && prev_rsi < 30) return -1;
    return 0;
}
