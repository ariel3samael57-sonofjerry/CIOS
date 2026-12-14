#include <stdint.h>

int dual_ma_crossover(const int32_t *prices, size_t n, int32_t short_ma, int32_t long_ma) {
    if (n < 2) return 0;
    int32_t s = 0, l = 0;
    for (size_t i = n - short_ma; i < n; ++i) s += prices[i];
    for (size_t i = n - long_ma; i < n; ++i) l += prices[i];
    s /= short_ma;
    l /= long_ma;
    if (s > l && prices[n-2] <= prices[n-1]) return 1;
    if (s < l && prices[n-2] >= prices[n-1]) return -1;
    return 0;
}
