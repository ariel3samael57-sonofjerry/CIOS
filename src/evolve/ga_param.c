#include <stdint.h>

static uint32_t pop[4] = {8, 16, 32, 64};
static uint32_t gens[3] = {50, 100, 200};

uint32_t ga_next_pop(uint32_t cur, uint32_t step) {
    if (step >= 4) return pop[0];
    return pop[step];
}

uint32_t ga_next_gen(uint32_t cur, uint32_t step) {
    if (step >= 3) return gens[0];
    return gens[step];
}
