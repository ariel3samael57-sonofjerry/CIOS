#include <stdint.h>

static uint64_t sim_step = 0;

void sim_step_inc(void) { sim_step++; }

uint64_t sim_step_get(void) { return sim_step; }

void sim_step_reset(void) { sim_step = 0; }
