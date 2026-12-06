#include <stdint.h>

static uint64_t step_state;

void stepper_init(uint64_t seed) {
    step_state = seed;
}

uint64_t stepper_step(void) {
    step_state = step_state * 6364136223846793005ULL + 1;
    return step_state;
}
