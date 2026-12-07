#include "ode_stepper.h"

// Initialize the ODE stepper
void ode_stepper_init(ode_stepper_t *stepper, double (*f)(double t, const double *y), double h) {
    stepper->f = f;
    stepper->h = h;
}

// Perform a single step of the ODE using Euler's method
void ode_stepper_step(ode_stepper_t *stepper, double *y, double t) {
    int n = sizeof(y) / sizeof(double); // Assuming y is an array of doubles
    double k[n];
    for (int i = 0; i < n; ++i) {
        k[i] = stepper->f(t, y);
    }
    for (int i = 0; i < n; ++i) {
        y[i] += stepper->h * k[i];
    }
}
