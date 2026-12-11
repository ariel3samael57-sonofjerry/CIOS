int cios_ga_crossover(int p1, int p2, unsigned mask) {
    return ((p1 & mask) | (p2 & ~mask));
}
#include <stdint.h>

/* paper-only ADX filter */
static uint32_t adx_strength_threshold(void) {
	return 25;
}
