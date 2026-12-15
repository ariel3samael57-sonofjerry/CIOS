#include <stdint.h>

uint64_t skynet_lcg(uint64_t *state) {
	*state = *state * 6364136223846793005ULL + 1;
	return *state;
}
