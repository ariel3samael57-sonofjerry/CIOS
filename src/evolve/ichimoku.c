#include <stdint.h>

/* paper-only Ichimoku cloud filter for evolve */
int ichimoku_cloud_filter(uint32_t *tenkan, uint32_t *kijun, uint32_t *span_a, uint32_t *span_b) {
    if (!tenkan || !kijun || !span_a || !span_b) return 0;
    if (*tenkan > *kijun && *span_a > *span_b) return 1;
    return 0;
}
