#include <stdint.h>

/* paper-only partial fill model for position sizing */
uint64_t cios_paper_partial_fill(uint64_t requested, uint32_t fill_bps)
{
	if (fill_bps > 10000)
		fill_bps = 10000;
	return (requested * (uint64_t)fill_bps) / 10000ULL;
}
