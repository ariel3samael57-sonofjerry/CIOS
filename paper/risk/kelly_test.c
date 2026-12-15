#include <stdbool.h>

static double kelly_fraction(double p, double b, double max_dd) {
    double q = 1.0 - p;
    double f = (p * b - q) / b;
    if (f < 0) f = 0;
    if (f > max_dd) f = max_dd;
    return f;
}

bool test_kelly_dd_cap(void) {
    return kelly_fraction(0.6, 2.0, 0.25) == 0.25;
}
