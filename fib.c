#include <stddef.h>

void fib_retrace(double high, double low, double *out, size_t n) {
    if (!out || n < 6) return;
    double levels[6] = {0.0, 0.236, 0.382, 0.5, 0.618, 1.0};
    double range = high - low;
    for (size_t i = 0; i < 6; i++) out[i] = high - range * levels[i];
}
