#include <stdint.h>

static double kelly_fraction(double p, double b) {
    if (b <= 0.0) return 0.0;
    return p - (1.0 - p) / b;
}

int kelly_test(void) {
    double f = kelly_fraction(0.6, 1.0);
    return (f > 0.19 && f < 0.21) ? 0 : 1;
}
