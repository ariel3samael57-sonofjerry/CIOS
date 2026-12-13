#include <stdint.h>

int adx_tune_threshold(uint32_t adx) {
	if (adx > 22) return 1;
	return 0;
}
