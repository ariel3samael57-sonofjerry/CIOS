#include <stdint.h>

static double euler_step(double y, double dydt, double dt) {
    return y + dydt * dt;
}

void seal_ode_hook(double *state, double (*f)(double), double dt, uint32_t steps) {
    for (uint32_t i = 0; i < steps; i++) {
        double dydt = f(*state);
        *state = euler_step(*state, dydt, dt);
    }
}
