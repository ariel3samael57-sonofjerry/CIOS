#include "krakenbot.h"

int donchian_breakout(const double *high, const double *low, const double *close,
                      size_t n, size_t period, int *signal) {
    if (n < period || !high || !low || !close || !signal) return -1;
    double upper = high[0];
    double lower = low[0];
    for (size_t i = 1; i < period; ++i) {
        if (high[i] > upper) upper = high[i];
        if (low[i] < lower) lower = low[i];
    }
    *signal = (close[n-1] > upper) ? 1 : (close[n-1] < lower) ? -1 : 0;
    return 0;
}
