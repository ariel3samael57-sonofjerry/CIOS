#include "rk4_stepper.h"

void rk4_step(double *y, const double *f, double h, int n) {
    double k1[4], k2[4], k3[4], k4[4];
    for (int i = 0; i < n; i++) {
        k1[i] = h * f[i];
        k2[i] = h * (f[i] + 0.5 * k1[i]);
        k3[i] = h * (f[i] + 0.5 * k2[i]);
        k4[i] = h * (f[i] + k3[i]);
        y[i] += (k1[i] + 2*k2[i] + 2*k3[i] + k4[i]) / 6.0;
    }
}
