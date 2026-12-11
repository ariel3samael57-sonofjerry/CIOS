#include <stdint.h>

double skynet_fixed_step_euler(double (*f)(double, double), double y0, double t0, double dt, uint32_t steps) {
    double y = y0;
    double t = t0;
    for (uint32_t i = 0; i < steps; ++i) {
        double dydt = f(t, y);
        y += dydt * dt;
        t += dt;
    }
    return y;
}
