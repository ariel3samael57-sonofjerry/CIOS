#include <stdint.h>

/* SEAL: basic ODE solver stub for toy harmonic oscillator */
void seal_step_harmonic(double *x, double *v, double dt) {
    double a = -*x;
    *v += a * dt;
    *x += *v * dt;
}
#include <stdint.h>

void seal_ode_step(double *state, double dt, uint32_t n) {
    for (uint32_t i = 0; i < n; i++) {
        state[i] += dt * state[i] * 0.01;
    }
}
