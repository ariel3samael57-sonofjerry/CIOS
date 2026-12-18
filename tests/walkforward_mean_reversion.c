#include <stdint.h>

static int32_t mean_rev_walkforward(const int32_t *prices, int32_t n, int32_t window) {
    if (n < window + 1) return 0;
    int32_t sum = 0;
    for (int32_t i = 0; i < window; i++) sum += prices[i];
    int32_t mean = sum / window;
    int32_t last = prices[window - 1];
    int32_t signal = (last > mean) ? -1 : 1;
    return signal * (prices[window] - mean);
}
