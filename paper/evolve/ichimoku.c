#include <stdint.h>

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
