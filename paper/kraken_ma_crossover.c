#include "cios.h"

int dual_ma_crossover(const double *prices, size_t n, int fast, int slow) {
    if (n < slow) return 0;
    double ma_fast = 0, ma_slow = 0;
    for (size_t i = n - fast; i < n; i++) ma_fast += prices[i];
    for (size_t i = n - slow; i < n; i++) ma_slow += prices[i];
    ma_fast /= fast; ma_slow /= slow;
    return (ma_fast > ma_slow) ? 1 : -1;
}
