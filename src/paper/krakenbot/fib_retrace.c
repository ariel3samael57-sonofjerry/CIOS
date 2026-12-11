#include <stdint.h>

static const double fib_levels[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};

double fib_retracement(double high, double low, int idx) {
	if (idx < 0 || idx >= 7) return 0.0;
	return high - (high - low) * fib_levels[idx];
}
