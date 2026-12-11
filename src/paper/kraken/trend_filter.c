#include <stdint.h>

double kalman_trend_update(double z, double x, double p) {
    double k = p / (p + 1.0);
    double x_new = x + k * (z - x);
    return x_new;
}
