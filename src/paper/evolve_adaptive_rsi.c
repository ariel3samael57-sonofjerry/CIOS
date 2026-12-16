#include <stdint.h>

float paper_evolve_adaptive_rsi(const float *prices, size_t n, uint32_t base_period) {
    if (n < 2 || base_period < 2) return 50.0f;
    uint32_t period = base_period;
    if (n > 20) period = (base_period * 3) / 2;
    float gain = 0.0f, loss = 0.0f;
    for (size_t i = 1; i < period && i < n; ++i) {
        float d = prices[i] - prices[i-1];
        if (d > 0) gain += d; else loss -= d;
    }
    float rs = (loss == 0.0f) ? 100.0f : gain / loss;
    return 100.0f - (100.0f / (1.0f + rs));
}
