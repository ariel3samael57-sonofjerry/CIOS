#include <stdint.h>

static const float fib_levels[5] = {0.236f, 0.382f, 0.5f, 0.618f, 0.786f};

void fib_retrace_levels(float high, float low, float *out, int n) {
    float diff = high - low;
    for (int i = 0; i < n && i < 5; i++) {
        out[i] = high - diff * fib_levels[i];
    }
}
