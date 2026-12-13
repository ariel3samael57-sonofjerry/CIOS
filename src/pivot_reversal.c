#include <stdint.h>

int32_t pivot_reversal_detect(const int32_t *prices, int32_t len, int32_t lookback) {
    if (len < lookback + 2) return 0;
    int32_t last = prices[len-1];
    int32_t prev = prices[len-2];
    int32_t high = prices[len-3];
    int32_t low = prices[len-3];
    for (int32_t i = len-lookback-1; i < len-2; i++) {
        if (prices[i] > high) high = prices[i];
        if (prices[i] < low) low = prices[i];
    }
    if (prev > high && last < prev) return -1;
    if (prev < low && last > prev) return 1;
    return 0;
}
