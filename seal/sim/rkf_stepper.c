#include "stepper.h"

static double rkf_step(double y, double h, double (*f)(double)) {
    double k1 = h * f(y);
    double k2 = h * f(y + k1/4);
    double k3 = h * f(y + 3*k1/32 + 9*k2/32);
    double k4 = h * f(y + 1932*k1/2197 - 7200*k2/2197 + 7296*k3/2197);
    double k5 = h * f(y + 439*k1/216 - 8*k2 + 3680*k3/513 - 845*k4/4104);
    double k6 = h * f(y - 8*k1/27 + 2*k2 - 3544*k3/2565 + 1859*k4/4104 - 11*k5/40);
    return y + 16*k1/135 + 6656*k3/12825 + 28561*k4/56430 - 9*k5/50 + 2*k6/55;
}

void seal_stepper_rkf(double *y, double h, double (*f)(double), int n) {
    for (int i = 0; i < n; i++) *y = rkf_step(*y, h, f);
}
