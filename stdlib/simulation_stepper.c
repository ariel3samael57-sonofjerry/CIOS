#include <stdint.h>

static uint64_t step_state;

/* Renamed from stepper_init/stepper_step (job #3409): those symbols
 * are the RigidBody2D physics stepper in cios/ai/physics_stepper.c.
 * This LCG generator keeps its own names. */
void lcg_stepper_init(uint64_t seed) {
    step_state = seed;
}

uint64_t lcg_stepper_step(void) {
    step_state = step_state * 6364136223846793005ULL + 1;
    return step_state;
}
