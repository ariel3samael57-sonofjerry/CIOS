#include <stdio.h>
#include <stdlib.h>

// Basic ODE solver example using Euler's method
double ode_euler(double (*f)(double, double), double y0, double t0, double tf, int n) {
    double h = (tf - t0) / n;
    double t = t0;
    double y = y0;

    for (int i = 0; i < n; i++) {
        y += f(t, y) * h;
        t += h;
    }

    return y;
}

// Example differential equation: dy/dt = -y
double example_f(double t, double y) {
    return -y;
}

int main() {
    double y0 = 1.0;
    double t0 = 0.0;
    double tf = 1.0;
    int n = 100;

    double result = ode_euler(example_f, y0, t0, tf, n);
    printf("ODE solution at t=%f: %f\n", tf, result);

    return 0;
}
