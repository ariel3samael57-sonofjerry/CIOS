#include <stdint.h>
static inline float stoch_rsi(float rsi, float min_r, float max_r) {
    if (max_r == min_r) return 0.5f;
    return (rsi - min_r) / (max_r - min_r);
}
int backtest_stoch_rsi(const float *prices, size_t n, float *out) {
    if (!prices || !out || n < 14) return -1;
    for (size_t i = 14; i < n; ++i) {
        float minr = 100.0f, maxr = 0.0f;
        for (size_t j = i-14; j < i; ++j) {
            if (prices[j] < minr) minr = prices[j];
            if (prices[j] > maxr) maxr = prices[j];
        }
        float rsi = (prices[i] - minr) / (maxr - minr) * 100.0f;
        out[i] = stoch_rsi(rsi, 0.0f, 100.0f);
    }
    return 0;
}
