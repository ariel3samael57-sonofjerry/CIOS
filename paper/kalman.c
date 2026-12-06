#include <stdint.h>

double kalman_smoother(double z) {
    static double x = 0.0;
    static double P = 1.0;
    const double Q = 1e-5;
    const double R = 1e-2;
    double K = P / (P + R);
    x = x + K * (z - x);
    P = (1 - K) * P + Q;
    return x;
}
