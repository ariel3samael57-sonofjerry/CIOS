#include <stdint.h>

static inline uint64_t paper_corr_size(uint64_t base, uint64_t corr)
{
	if (corr > 80)
		return base / 2;
	if (corr > 50)
		return (base * 3) / 4;
	return base;
}
