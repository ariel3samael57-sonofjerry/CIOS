#include <stdint.h>

static int32_t mean_rev_walkforward(const int32_t *prices, int32_t n, int32_t window) {
    if (n < window + 1) return 0;
    int64_t sum = 0;
    for (int32_t i = 0; i < window; i++) sum += prices[i];
    int32_t signals = 0;
    for (int32_t i = window; i < n; i++) {
        int32_t mean = sum / window;
        if (prices[i] < mean - 50) signals++;
        else if (prices[i] > mean + 50) signals--;
        sum -= prices[i - window];
        sum += prices[i];
    }
    return signals;
}
