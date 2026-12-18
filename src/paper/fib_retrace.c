#include <stdint.h>

static const double FIB_LEVELS[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};

void fib_retrace_levels(double high, double low, double *out, uint32_t n)
{
    if (n > 7) n = 7;
    double range = high - low;
    for (uint32_t i = 0; i < n; i++) {
        out[i] = high - range * FIB_LEVELS[i];
    }
}
double fib_retrace(double high, double low, int pct) {
    double d = high - low;
    if (pct == 0) return high;
    if (pct == 236) return high - d * 0.236;
    if (pct == 382) return high - d * 0.382;
    if (pct == 500) return high - d * 0.5;
    if (pct == 618) return high - d * 0.618;
    if (pct == 786) return high - d * 0.786;
    return low;
}
