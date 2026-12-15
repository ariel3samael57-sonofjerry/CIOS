#include <stddef.h>

double rsi_divergence_scorer(const double *prices, const double *rsi, size_t n) {
	if (n < 2) return 0.0;
	double pd = prices[n-1] - prices[n-2];
	double rd = rsi[n-1] - rsi[n-2];
	if ((pd > 0.0 && rd < 0.0) || (pd < 0.0 && rd > 0.0))
		return 1.0;
	return 0.0;
}
