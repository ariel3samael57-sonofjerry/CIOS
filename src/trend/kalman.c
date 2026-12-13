#include <stdint.h>

double kalman_trend(double z) {
    static double x = 0.0;
    static double p = 1.0;
    const double q = 1e-5;
    const double r = 0.1;
    double k = p / (p + r);
    x = x + k * (z - x);
    p = (1.0 - k) * p + q;
    return x;
}
