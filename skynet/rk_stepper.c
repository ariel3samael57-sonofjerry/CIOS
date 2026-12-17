#include <stddef.h>

void rk4_step(double (*f)(double, double), double *y, double t, double dt, size_t n) {
    for (size_t i = 0; i < n; i++) {
        double k1 = dt * f(t, y[i]);
        double k2 = dt * f(t + dt/2, y[i] + k1/2);
        double k3 = dt * f(t + dt/2, y[i] + k2/2);
        double k4 = dt * f(t + dt, y[i] + k3);
        y[i] += (k1 + 2*k2 + 2*k3 + k4) / 6;
    }
}
