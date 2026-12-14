#include <stdint.h>

int donchian_breakout(const int32_t *p, int n, int per) {
	if (n < per) return 0;
	int32_t hi = p[n-per], lo = p[n-per];
	for (int i = n-per+1; i < n; ++i) {
		if (p[i] > hi) hi = p[i];
		if (p[i] < lo) lo = p[i];
	}
	if (p[n-1] > hi) return 1;
	if (p[n-1] < lo) return -1;
	return 0;
}
#include <stddef.h>

int donchian_breakout(const double *high, const double *low, double price, size_t n, size_t period) {
    if (!high || !low || n < period) return 0;
    double ch = high[0];
    double cl = low[0];
    for (size_t i = 1; i < period && i < n; ++i) {
        if (high[i] > ch) ch = high[i];
        if (low[i] < cl) cl = low[i];
    }
    if (price > ch) return 1;
    if (price < cl) return -1;
    return 0;
}
