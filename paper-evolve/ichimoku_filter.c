#include <stdint.h>
static inline int ichimoku_cloud_filter(int32_t tenkan, int32_t kijun, int32_t span_a, int32_t span_b, int32_t close) {
    if (close > span_a && close > span_b && tenkan > kijun) return 1;
    if (close < span_a && close < span_b && tenkan < kijun) return -1;
    return 0;
}
