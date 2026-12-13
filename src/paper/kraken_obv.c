#include <stdint.h>

int32_t obv_trend_confirm(const int32_t *prices, const int32_t *volumes, size_t n) {
    if (n < 2) return 0;
    int32_t obv = 0;
    for (size_t i = 1; i < n; ++i) {
        if (prices[i] > prices[i-1]) obv += volumes[i];
        else if (prices[i] < prices[i-1]) obv -= volumes[i];
    }
    int32_t slope = (obv > 0) ? 1 : (obv < 0) ? -1 : 0;
    int32_t price_slope = (prices[n-1] > prices[0]) ? 1 : (prices[n-1] < prices[0]) ? -1 : 0;
    return (slope == price_slope && slope != 0) ? 1 : 0;
}
