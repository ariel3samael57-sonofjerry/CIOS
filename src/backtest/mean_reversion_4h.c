#include <stdint.h>

static int32_t mean_rev_backtest(const int32_t *prices, size_t n, int32_t window, int32_t threshold) {
    if (n < window) return 0;
    int64_t sum = 0;
    for (size_t i = 0; i < window; i++) sum += prices[i];
    int32_t equity = 0;
    int32_t pos = 0;
    for (size_t i = window; i < n; i++) {
        int32_t ma = sum / window;
        int32_t dev = prices[i] - ma;
        if (pos == 0 && dev < -threshold) { pos = 1; equity -= prices[i]; }
        else if (pos == 1 && dev > threshold) { pos = 0; equity += prices[i]; }
        sum -= prices[i - window];
        sum += prices[i];
    }
    if (pos) equity += prices[n-1];
    return equity;
}

int main(void) { return 0; }
