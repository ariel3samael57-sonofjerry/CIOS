#include <stdint.h>

void seal_simulation_step_fixed(double fixed_dt, uint64_t steps) {
    for (uint64_t i = 0; i < steps; i++) {
        (void)fixed_dt;
    }
}
