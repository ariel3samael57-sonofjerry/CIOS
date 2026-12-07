#include <stddef.h>

/* paper-only max drawdown for evolve fitness */
double max_drawdown(const double *equity, size_t n)
{
	if (!equity || n == 0)
		return 0.0;
	double peak = equity[0];
	double mdd = 0.0;
	for (size_t i = 1; i < n; i++) {
		if (equity[i] > peak)
			peak = equity[i];
		double dd = (peak - equity[i]) / peak;
		if (dd > mdd)
			mdd = dd;
	}
	return mdd;
}
