#include <stdint.h>

uint64_t paper_slippage_cost(uint64_t vol, uint8_t tier) {
	if (tier == 0) return vol / 1000;
	if (tier == 1) return vol / 500;
	return vol / 200;
}
