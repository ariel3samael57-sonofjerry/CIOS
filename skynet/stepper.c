#include <stdint.h>
void skynet_step(uint64_t t, uint64_t *events, uint64_t n) {
  for (uint64_t i = 0; i < n; i++) {
    if (events[i] <= t) events[i] = t + 1;
  }
}
#include <stdint.h>

/* Renamed from stepper_step (job #3409): that symbol is the
 * RigidBody2D physics stepper in cios/ai/physics_stepper.c. This
 * skeleton keeps its own name. */
void skynet_stepper_step(uint64_t time_unit) {
    if (time_unit == 0) {
        /* skeleton time-unit check */
    }
}
