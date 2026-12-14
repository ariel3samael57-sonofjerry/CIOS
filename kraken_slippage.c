#include <stdint.h>

double kraken_slippage(uint64_t order_size, uint64_t depth) {
	if (depth == 0) return 1.0;
	return (double)order_size / (double)depth;
}
