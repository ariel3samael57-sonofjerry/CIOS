#include <stdint.h>

static inline double ode_euler_step(double y, double dydt, double dt) {
    return y + dydt * dt;
}

void ode_integrate(double *y, double (*f)(double, double), double t0, double t1, double dt, uint32_t steps) {
    double t = t0;
    for (uint32_t i = 0; i < steps && t < t1; ++i) {
        double dydt = f(*y, t);
        *y = ode_euler_step(*y, dydt, dt);
        t += dt;
    }
}
