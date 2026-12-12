void cios_sim_step(void) {
	/* paper-only stub */
	(void)0;
}
#include <stdint.h>

static int32_t step_numerics(int32_t x, int32_t v) {
    int32_t a = (x * 3) - (v / 2);
    return x + v + (a >> 1);
}

int32_t skynet_sim_step(int32_t pos, int32_t vel, uint32_t steps) {
    for (uint32_t i = 0; i < steps; i++) {
        pos = step_numerics(pos, vel);
    }
    return pos;
}
