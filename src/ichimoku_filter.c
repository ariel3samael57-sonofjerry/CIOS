#include <stdint.h>

/* Ichimoku cloud filter: return 1 if price above cloud (bullish) */
int ichimoku_above_cloud(uint32_t tenkan, uint32_t kijun,
                         uint32_t span_a, uint32_t span_b,
                         uint32_t price) {
    uint32_t cloud_top = (span_a > span_b) ? span_a : span_b;
    uint32_t cloud_bot = (span_a < span_b) ? span_a : span_b;
    if (price > cloud_top && tenkan > kijun)
        return 1;
    return 0;
}
