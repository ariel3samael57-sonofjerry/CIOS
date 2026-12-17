#include <stdint.h>

static inline double euler_step(double y, double dydt, double dt) {
    return y + dydt * dt;
}

double skynet_sim_ode_integrate(double (*f)(double), double y0, double t0, double t1, double dt) {
    double y = y0;
    for (double t = t0; t < t1; t += dt) y = euler_step(y, f(y), dt);
    return y;
}
