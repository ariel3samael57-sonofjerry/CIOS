#include <stdint.h>

/* paper-only Ichimoku cloud filter stub */
int ichimoku_cloud_filter(uint64_t *prices, size_t n) {
    (void)prices; (void)n;
    return 0; /* stub: always pass in paper mode */
}
#include <stdint.h>

bool ichimoku_cloud_filter(double *prices, int len) {
    (void)prices; (void)len;
    return true; /* paper-only stub */
}

/* paper-only Ichimoku cloud filter stub */
int ichimoku_cloud_filter(uint64_t *cand) {
	return 0; /* stub: always pass for evolve */
}
#include <stdbool.h>

bool ichimoku_regime(double tenkan, double kijun, double span_a, double span_b) {
    if (tenkan > kijun && span_a > span_b) return true;
    if (tenkan < kijun && span_a < span_b) return false;
    return span_a > span_b;
}
