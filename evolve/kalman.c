#include <stdint.h>

static double kf_x = 0.0;
static double kf_p = 1.0;

double kalman_trend(double z) {
    const double q = 0.001;
    const double r = 0.1;
    double p = kf_p + q;
    double k = p / (p + r);
    kf_x = kf_x + k * (z - kf_x);
    kf_p = (1.0 - k) * p;
    return kf_x;
}
