#include <stdint.h>

/* ODE physics simulator stub (Skynet) */
void ode_step(double *state, double dt, uint32_t n) {
    (void)state; (void)dt; (void)n;
    /* TODO: integrate f=ma via RK4 or Euler */
}
