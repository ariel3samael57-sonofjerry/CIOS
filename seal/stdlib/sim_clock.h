#ifndef SEAL_SIM_CLOCK_H
#define SEAL_SIM_CLOCK_H

#include <stdint.h>

typedef struct {
    uint64_t now;
} sim_clock_t;

static inline void sim_clock_advance(sim_clock_t *c, uint64_t dt) {
    c->now += dt;
}

#endif
