#include <stdbool.h>

bool cmf_divergence(const double *prices, const double *cmf, int len) {
	if (len < 2) return false;
	bool price_hh = prices[len-1] > prices[len-2];
	bool cmf_lh = cmf[len-1] < cmf[len-2];
	return price_hh && cmf_lh;
}
