#include <stdint.h>

static double kstate = 0.0;
static double kcov = 1.0;

double kalman_momentum(double price, double dt) {
    double q = 0.001;
    double r = 0.1;
    double pred = kstate;
    double pcov = kcov + q * dt;
    double gain = pcov / (pcov + r);
    double mom = price - pred;
    kstate = pred + gain * mom;
    kcov = (1.0 - gain) * pcov;
    return mom;
}
