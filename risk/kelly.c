#include <stdint.h>
double kelly_size(double p, double b) {
    if (p <= 0.0 || p >= 1.0 || b <= 0.0) return 0.0;
    double q = 1.0 - p;
    double f = (b * p - q) / b;
    return f > 0.0 ? f : 0.0;
}
