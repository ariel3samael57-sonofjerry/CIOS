#include <stdint.h>

uint32_t stem_units_sim(uint32_t steps) {
    uint32_t u = 1;
    for (uint32_t i = 0; i < steps; i++) u = (u * 3) + 1;
    return u;
}
