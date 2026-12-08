#include <stdint.h>

static inline float stoch_k(float close, float low_n, float high_n) {
    if (high_n == low_n) return 50.0f;
    return 100.0f * (close - low_n) / (high_n - low_n);
}

static inline float stoch_signal(float k1, float k2, float k3) {
    return (k1 + k2 + k3) / 3.0f;
}
