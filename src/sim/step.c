#include <stdint.h>

uint64_t clock_now(void);
void clock_advance(uint64_t);

void sim_step(uint64_t n) {
	clock_advance(n);
}
