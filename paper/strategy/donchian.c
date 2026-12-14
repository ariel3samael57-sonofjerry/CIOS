#include <stddef.h>

int donchian_breakout(const double *high, const double *low, double price, size_t n, size_t period) {
    if (!high || !low || n < period) return 0;
    double ch = high[0];
    double cl = low[0];
    for (size_t i = 1; i < period && i < n; ++i) {
        if (high[i] > ch) ch = high[i];
        if (low[i] < cl) cl = low[i];
    }
    if (price > ch) return 1;
    if (price < cl) return -1;
    return 0;
}
