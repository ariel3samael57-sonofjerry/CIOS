#ifndef SKYNET_CLOCK_H
#define SKYNET_CLOCK_H
#include <stdint.h>
uint64_t skynet_sim_now(void);
void skynet_sim_advance(uint64_t delta);
#endif
