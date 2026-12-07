#include <stdio.h>
#include <stdlib.h>
#include <math.h>

// Define the ODE system to simulate
void odesys(double t, double *y, double *dydt) {
    dydt[0] = -2.0 * y[0]; // Example: simple decay
}

// Simple Euler method ODE stepper
void euler_step(double t, double *y, double h) {
    double k[1];
    odesys(t, y, k);
    for (int i = 0; i < 1; ++i) {
        y[i] += h * k[i];
    }
}

int main() {
    double y[1] = {1.0}; // Initial condition
    double t = 0.0;
    double h = 0.1; // Step size
    int steps = 10;

    printf("Initial conditions: t = %.2f, y[0] = %.2f\n", t, y[0]);
    for (int i = 0; i < steps; ++i) {
        euler_step(t, y, h);
        t += h;
        printf("Step %d: t = %.2f, y[0] = %.2f\n", i + 1, t, y[0]);
    }

    return 0;
}
