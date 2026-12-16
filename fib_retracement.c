#include <stddef.h>

/* paper-only fib retracement for support/resistance */
void fib_retrace_levels(double high, double low, double *levels, size_t n)
{
	if (n < 7 || !levels) return;
	double diff = high - low;
	levels[0] = high;
	levels[1] = high - diff * 0.236;
	levels[2] = high - diff * 0.382;
	levels[3] = high - diff * 0.5;
	levels[4] = high - diff * 0.618;
	levels[5] = high - diff * 0.786;
	levels[6] = low;
}
