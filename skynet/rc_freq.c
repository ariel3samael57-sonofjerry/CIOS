#include <math.h>

double rc_magnitude(double f, double R, double C) {
    double w = 6.283185307179586 * f;
    double x = w * R * C;
    return 1.0 / sqrt(1.0 + x * x);
}
