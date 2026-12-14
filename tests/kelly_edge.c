#include <stdint.h>

double kelly_fraction(double p, double b) {
    if (p <= 0.0 || p >= 1.0 || b <= 0.0) return 0.0;
    if (p == 0.5 && b == 1.0) return 0.0;
    double f = p - (1.0 - p) / b;
    if (f < 0.0) return 0.0;
    if (f > 1.0) return 1.0;
    return f;
}
