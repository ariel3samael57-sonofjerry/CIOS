#include <stdint.h>
static uint32_t pop[4] = {8,16,32,64};
uint32_t evolve_tune(uint32_t gen) {
    if (gen < 10) return pop[0];
    if (gen < 50) return pop[1];
    if (gen < 200) return pop[2];
    return pop[3];
}
