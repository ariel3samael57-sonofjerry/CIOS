#include "seal_fixed.h"

void pendulum_step(fixed_t *theta, fixed_t *omega, fixed_t g, fixed_t l, fixed_t dt) {
    fixed_t accel = fixed_mul(g, fixed_div(fixed_sin(*theta), l));
    *omega = fixed_sub(*omega, fixed_mul(accel, dt));
    *theta = fixed_add(*theta, fixed_mul(*omega, dt));
}
