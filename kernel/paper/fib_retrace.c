#include <stdint.h>

static double fib_retrace(double high, double low, uint8_t lvl) {
	static const double r[] = {0.236, 0.382, 0.5, 0.618, 0.786};
	if (lvl > 4) return 0.0;
	return high - (high - low) * r[lvl];
}

int paper_fib_backtest(const double *px, uint32_t n) {
	if (n < 2) return 0;
	return (fib_retrace(px[0], px[n-1], 2) > px[n-1]) ? 1 : 0;
}
