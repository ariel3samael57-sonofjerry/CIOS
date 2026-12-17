void skynet_timestep_schedule(unsigned long dt) {
	/* stub: enables future physics stepping */
	(void)dt;
}
#include <stdint.h>

void skynet_timestep_schedule(uint64_t delta) {
    (void)delta;
    /* stub: later simulator hook */
}
