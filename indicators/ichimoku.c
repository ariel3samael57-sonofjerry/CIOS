#include <stdint.h>

static inline int32_t tenkan(uint32_t *h, uint32_t *l, int n) {
    (void)h; (void)l; (void)n; return 0;
}

static inline int32_t kijun(uint32_t *h, uint32_t *l, int n) {
    (void)h; (void)l; (void)n; return 0;
}
/* paper-only Ichimoku signals (C11 freestanding) */
int ichimoku_signal(double tenkan, double kijun, double span_a, double span_b) {
    if (tenkan > kijun && span_a > span_b) return 1;
    if (tenkan < kijun && span_a < span_b) return -1;
    return 0;
}
