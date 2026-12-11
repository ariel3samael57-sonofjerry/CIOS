#include <stdint.h>

static double x = 0.0;
static double p = 1.0;

double kalman_update(double z, double q, double r) {
    p += q;
    double k = p / (p + r);
    x += k * (z - x);
    p *= (1.0 - k);
    return x;
}
