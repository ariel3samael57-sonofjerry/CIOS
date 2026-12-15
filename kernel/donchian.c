#include <stdbool.h>
#include <stddef.h>

bool donchian_breakout(const double *p, size_t n, size_t period) {
    if (n < period + 1 || period < 2) return false;
    double hi = p[n-period-1], lo = p[n-period-1];
    for (size_t i = n-period; i < n-1; ++i) {
        if (p[i] > hi) hi = p[i];
        if (p[i] < lo) lo = p[i];
    }
    return p[n-1] > hi || p[n-1] < lo;
}
