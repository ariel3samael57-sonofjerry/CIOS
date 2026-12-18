#include <stdint.h>
static int32_t walkforward_meanrev(const int32_t *prices, int n, int window) {
    if (n < window + 1) return 0;
    int32_t sum = 0;
    for (int i = 0; i < window; i++) sum += prices[i];
    int32_t mean = sum / window;
    int32_t ret = 0;
    for (int i = window; i < n; i++) {
        if (prices[i] < mean) ret += (mean - prices[i]);
        sum += prices[i] - prices[i - window];
        mean = sum / window;
    }
    return ret;
}
