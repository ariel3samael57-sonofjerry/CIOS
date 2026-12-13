#include <stdbool.h>

bool paper_risk_correlation_break(double corr, double thresh) {
    if (corr < 0.0) corr = -corr;
    return corr > thresh;
}
#include <stdint.h>

static inline uint64_t paper_corr_size(uint64_t base, uint64_t corr)
{
	if (corr > 80)
		return base / 2;
	if (corr > 50)
		return (base * 3) / 4;
	return base;
}
