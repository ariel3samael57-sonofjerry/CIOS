#include <stdint.h>

int ichimoku_above_cloud(uint64_t tenkan, uint64_t kijun, uint64_t span_a, uint64_t span_b, uint64_t price) {
    uint64_t cloud_top = span_a > span_b ? span_a : span_b;
    uint64_t cloud_bot = span_a < span_b ? span_a : span_b;
    if (price > cloud_top && tenkan > kijun) return 1;
    return 0;
}
/* paper-only Ichimoku cloud filter stub */
int ichimoku_cloud_filter(void) {
    /* TODO: implement paper indicator */
    return 0;
}
