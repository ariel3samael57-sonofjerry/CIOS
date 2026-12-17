#include <stddef.h>

static double aroon_up(const double *high, size_t len, int period) {
    if (len < (size_t)period) return 0.0;
    size_t max_i = len - 1;
    for (size_t i = len - period; i < len; ++i)
        if (high[i] > high[max_i]) max_i = i;
    return ((period - (len - 1 - max_i)) * 100.0) / period;
}

static double aroon_down(const double *low, size_t len, int period) {
    if (len < (size_t)period) return 0.0;
    size_t min_i = len - 1;
    for (size_t i = len - period; i < len; ++i)
        if (low[i] < low[min_i]) min_i = i;
    return ((period - (len - 1 - min_i)) * 100.0) / period;
}
