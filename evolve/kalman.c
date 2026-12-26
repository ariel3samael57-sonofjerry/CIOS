#include <stdint.h>

static double x = 0.0;
static double P = 1.0;

double kalman_update(double z, double Q, double R) {
    double K = P / (P + R);
    x = x + K * (z - x);
    P = (1.0 - K) * P + Q;
    return x;
}

double kalman_smooth(double price) {
    return kalman_update(price, 1e-5, 1e-3);
}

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
