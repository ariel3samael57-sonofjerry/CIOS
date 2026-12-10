#include <stddef.h>

int donchian_breakout(const double *high, const double *low, size_t n, size_t period, double *upper, double *lower) {
    if (!high || !low || !upper || !lower || n < period || period == 0) return 0;
    double maxh = high[0];
    double minl = low[0];
    for (size_t i = 1; i < period; ++i) {
        if (high[i] > maxh) maxh = high[i];
        if (low[i] < minl) minl = low[i];
    }
    *upper = maxh;
    *lower = minl;
    return 1;
}
