// simple ODE solver using numeric vectors (Euler)
void ode_step(double *y, int n, double dt) {
    for (int i = 0; i < n; i++) {
        y[i] = y[i] + (-y[i] * dt);
    }
}
#include <stddef.h>

double ode_euler(double y, double dt, double (*f)(double, double)) {
    if (!f) return y;
    return y + dt * f(0.0, y);
}
