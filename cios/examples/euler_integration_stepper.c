#include <stdio.h>

// Simple Euler integration stepper example
void eulerIntegration(double *y, double h, int n) {
    // Initial conditions
    y[0] = 0.0;
    y[1] = 1.0;

    // Euler method to integrate dy/dt = t^2
    for (int i = 1; i < n; ++i) {
        y[i + 1] = y[i] + h * (i * i);
    }
}

int main() {
    const int n = 10;
    const double h = 0.1;
    double y[n];

    eulerIntegration(y, h, n);

    printf("Time\tValue\n");
    for (int i = 0; i < n; ++i) {
        printf("%f\t%f\n", i * h, y[i]);
    }

    return 0;
}
