#include <stdint.h>

static double synth_price(uint64_t step) {
	return 100.0 + ((step * 17) % 500) * 0.01;
}
