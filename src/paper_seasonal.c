#include <stddef.h>

int detect_seasonal_pattern(const double *prices, size_t n, size_t period) {
    if (!prices || n < period * 2) return 0;
    double sum = 0.0;
    for (size_t i = 0; i < period; i++) {
        sum += prices[i] - prices[i + period];
    }
    return (sum > 0.0) ? 1 : -1;
}
