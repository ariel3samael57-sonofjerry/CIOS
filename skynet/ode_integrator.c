#include <stdint.h>

/* simple Euler ODE stepper (paper only) */
static void step_ode(double *y, double dt, uint32_t n) {
    for (uint32_t i = 0; i < n; i++) {
        y[i] += dt * y[i]; /* placeholder rhs */
    }
}
