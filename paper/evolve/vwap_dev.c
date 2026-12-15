#include <stdint.h>

static inline int32_t vwap_dev_signal(uint64_t sum_pv, uint64_t sum_v, uint64_t price, uint32_t threshold)
{
	if (sum_v == 0) return 0;
	uint64_t vwap = sum_pv / sum_v;
	uint64_t dev = (price > vwap) ? (price - vwap) : (vwap - price);
	uint64_t pct = (dev * 10000) / vwap;
	if (pct > threshold) return (price > vwap) ? 1 : -1;
	return 0;
}
