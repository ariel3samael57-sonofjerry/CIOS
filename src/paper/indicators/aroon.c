#include <stddef.h>

double aroon_oscillator(const double *high, const double *low, size_t len, int period) {
    if (!high || !low || len < (size_t)period || period <= 0) return 0.0;
    int up = 0, down = 0;
    double max_h = high[len - period];
    double min_l = low[len - period];
    for (int i = 1; i < period; ++i) {
        size_t idx = len - period + i;
        if (high[idx] > max_h) { max_h = high[idx]; up = i; }
        if (low[idx] < min_l) { min_l = low[idx]; down = i; }
    }
    double a_up = ((period - 1 - up) / (double)(period - 1)) * 100.0;
    double a_down = ((period - 1 - down) / (double)(period - 1)) * 100.0;
    return a_up - a_down;
}
