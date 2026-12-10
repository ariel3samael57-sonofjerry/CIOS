#include <stdint.h>

/* paper-only Ichimoku cloud filter for evolve candidate pool */
int ichimoku_cloud_filter(uint32_t tenkan, uint32_t kijun, uint32_t span_a, uint32_t span_b) {
    if (tenkan > kijun && span_a > span_b) {
        return 1; /* bullish cloud, keep candidate */
    }
    return 0; /* filter out */
}
