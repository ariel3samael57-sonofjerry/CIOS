#include <stddef.h>

void fib_retrace(double high, double low, double *levels, size_t n) {
    static const double ratios[6] = {0.0, 0.236, 0.382, 0.5, 0.618, 1.0};
    double diff = high - low;
    for (size_t i = 0; i < n && i < 6; ++i)
        levels[i] = high - diff * ratios[i];
}
#include <stdint.h>

double fib_retrace(double high, double low, uint8_t pct) {
    double range = high - low;
    if (pct == 0) return high;
    if (pct == 100) return low;
    if (pct == 236) return high - range * 0.236;
    if (pct == 382) return high - range * 0.382;
    if (pct == 618) return high - range * 0.618;
    return high - range * 0.5;
}
