#include <stdint.h>

double kelly_fraction(double p, double b) {
    if (p <= 0.0 || p >= 1.0 || b <= 0.0) return 0.0;
    double q = 1.0 - p;
    double f = (p * b - q) / b;
    return f > 0.0 ? f : 0.0;
}
#include <stdint.h>

double kelly_variant(double p, double b) {
    if (b <= 0.0) return 0.0;
    return p - (1.0 - p) / b;
}
