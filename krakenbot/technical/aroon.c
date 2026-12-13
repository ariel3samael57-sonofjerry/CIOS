#include <stdint.h>
static inline int32_t aroon_up(const int32_t *high, int32_t n, int32_t len) {
    int32_t since = 0; int32_t max = high[0];
    for (int32_t i = 1; i < len && i <= n; ++i) if (high[i] > max) { max = high[i]; since = i; }
    return ((n - since) * 100) / n;
}
static inline int32_t aroon_down(const int32_t *low, int32_t n, int32_t len) {
    int32_t since = 0; int32_t min = low[0];
    for (int32_t i = 1; i < len && i <= n; ++i) if (low[i] < min) { min = low[i]; since = i; }
    return ((n - since) * 100) / n;
}
int32_t aroon_osc(const int32_t *high, const int32_t *low, int32_t n, int32_t len) {
    if (len < 2 || n < 1) return 0;
    return aroon_up(high, n, len) - aroon_down(low, n, len);
}
