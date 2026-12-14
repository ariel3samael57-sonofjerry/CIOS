int cios_step_simulation(int state) {
    return state + 1;
}

int main(void) {
    if (cios_step_simulation(0) != 1) return 1;
    if (cios_step_simulation(41) != 42) return 1;
    return 0;
}
#include <stdint.h>

typedef int32_t fixed_t;

void simulation_step(fixed_t *state, fixed_t dt, fixed_t input) {
    *state += (input * dt) >> 16;
}
