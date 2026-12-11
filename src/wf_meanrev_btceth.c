#include <stdint.h>

static int32_t rolling_zscore(int32_t *prices, int32_t n, int32_t window) {
    if (n < window) return 0;
    int64_t sum = 0, sq = 0;
    for (int32_t i = n - window; i < n; i++) { sum += prices[i]; sq += (int64_t)prices[i] * prices[i]; }
    int64_t mean = sum / window;
    int64_t var = (sq / window) - (mean * mean);
    int32_t sd = var > 0 ? (int32_t)(var / 100) : 1;
    return (int32_t)((prices[n-1] - mean) * 100 / sd);
}

int32_t wf_meanrev_validate(int32_t *btc, int32_t *eth, int32_t len, int32_t window) {
    int32_t passes = 0;
    for (int32_t i = window; i < len; i += window / 2) {
        int32_t z = rolling_zscore(btc, i, window) - rolling_zscore(eth, i, window);
        if (z < -200 || z > 200) passes++;
    }
    return passes;
}
