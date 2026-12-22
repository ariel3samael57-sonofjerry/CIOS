#include <stdint.h>

void elder_ray(const double *high, const double *low, const double *close,
               double *bull, double *bear, size_t n, double alpha) {
    if (n == 0) return;
    double ema = close[0];
    bull[0] = high[0] - ema;
    bear[0] = low[0] - ema;
    for (size_t i = 1; i < n; ++i) {
        ema = alpha * close[i] + (1.0 - alpha) * ema;
        bull[i] = high[i] - ema;
        bear[i] = low[i] - ema;
    }
}
