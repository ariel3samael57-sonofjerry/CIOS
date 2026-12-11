#include "indicators.h"

static inline double ichimoku_tenkan(double h, double l) { return (h + l) / 2.0; }
static inline double ichimoku_kijun(double h, double l) { return (h + l) / 2.0; }
static inline double ichimoku_span_a(double t, double k) { return (t + k) / 2.0; }
static inline double ichimoku_span_b(double h, double l) { return (h + l) / 2.0; }
#include <stdint.h>

static inline int32_t tenkan(uint32_t *h, uint32_t *l, size_t n) {
    uint32_t hi = h[0], lo = l[0];
    for (size_t i = 1; i < n && i < 9; i++) { if (h[i] > hi) hi = h[i]; if (l[i] < lo) lo = l[i]; }
    return (int32_t)((hi + lo) / 2);
}

static inline int32_t kijun(uint32_t *h, uint32_t *l, size_t n) {
    uint32_t hi = h[0], lo = l[0];
    for (size_t i = 1; i < n && i < 26; i++) { if (h[i] > hi) hi = h[i]; if (l[i] < lo) lo = l[i]; }
    return (int32_t)((hi + lo) / 2);
}

#include <stdbool.h>

bool ichimoku_cloud_filter_stub(double *prices, int len) {
    (void)prices;
    (void)len;
    return true;
}
