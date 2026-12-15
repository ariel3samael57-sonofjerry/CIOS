void cios_sim_integrate(double *state, double dt, int n) {
    for (int i = 0; i < n; i++) {
        state[i] += dt * state[i];
    }
}
#include <stdint.h>

static double integrate_step(double state, double deriv, double dt) {
    return state + deriv * dt;
}

int main(void) {
    double s = 0.0;
    s = integrate_step(s, 1.0, 0.5);
    return (s == 0.5) ? 0 : 1;
}
/* simulation timestep integrator stub */
void cios_sim_step(double dt) {
    (void)dt;
}
