#include <stddef.h>

double cios_momentum_oscillator(const double *prices, size_t len, size_t period) {
    if (!prices || len <= period || period == 0) return 0.0;
    double sum = 0.0;
    for (size_t i = len - period; i < len; ++i) {
        sum += prices[i] - prices[i - 1];
    }
    return sum / (double)period;
}
