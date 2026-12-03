#include <stdint.h>
#include <stdbool.h>

typedef struct {
    float k;
    float d;
} StochState;

bool stoch_crossover_filter(const float *close, size_t n, size_t period, StochState *out) {
    if (n < period || period < 2) return false;
    float hh = close[n - period];
    float ll = close[n - period];
    for (size_t i = n - period; i < n; i++) {
        if (close[i] > hh) hh = close[i];
        if (close[i] < ll) ll = close[i];
    }
    float range = hh - ll;
    if (range == 0.0f) return false;
    float k = (close[n - 1] - ll) / range * 100.0f;
    
    float sum = 0.0f;
    for (size_t i = n - 3; i < n; i++) {
        float hh2 = close[i];
        float ll2 = close[i];
        for (size_t j = i - period + 1; j <= i; j++) {
            if (close[j] > hh2) hh2 = close[j];
            if (close[j] < ll2) ll2 = close[j];
        }
        float r2 = hh2 - ll2;
        if (r2 != 0.0f) sum += (close[i] - ll2) / r2 * 100.0f;
    }
    float d = sum / 3.0f;
    
    if (out) {
        out->k = k;
        out->d = d;
    }
    
    if (n < 4) return false;
    float prev_k = 0.0f;
    float prev_d = 0.0f;
    float hh3 = close[n - 1 - period];
    float ll3 = close[n - 1 - period];
    for (size_t i = n - 1 - period; i < n - 1; i++) {
        if (close[i] > hh3) hh3 = close[i];
        if (close[i] < ll3) ll3 = close[i];
    }
    float r3 = hh3 - ll3;
    if (r3 != 0.0f) prev_k = (close[n - 2] - ll3) / r3 * 100.0f;
    return (prev_k <= prev_d && k > d) || (prev_k >= prev_d && k < d);
}
