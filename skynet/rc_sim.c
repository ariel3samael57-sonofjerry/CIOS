#include <math.h>

double rc_voltage(double v0, double t, double r, double c) {
    if (r <= 0 || c <= 0) return v0;
    return v0 * exp(-t / (r * c));
}
