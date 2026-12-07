#include <stdio.h>
#include <stdlib.h>
#include "ode_stepper.h"

// Example ODE function dy/dt = -2y
double example_ode(double t, const double *y) {
    return -2 * y[0];
}

int main() {
    double y[1] = {1.0}; // Initial condition y(0) = 1
    ode_stepper_t stepper;
    ode_stepper_init(&stepper, example_ode, 0.1);

    printf("Initial y: %f\n", y[0]);
    for (int i = 0; i < 10; ++i) {
        ode_stepper_step(&stepper, y, 0.1 * i);
        printf("y at t=%.1f: %f\n", 0.1 * i, y[0]);
    }

    return 0;
}
