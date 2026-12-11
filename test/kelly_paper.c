#include <stdint.h>

static double kelly_fraction(double p, double b) {
    if (p <= 0.0 || p >= 1.0 || b <= 0.0) return 0.0;
    return p - (1.0 - p) / b;
}

int main(void) {
    double f = kelly_fraction(0.6, 1.0);
    if (f < 0.19 || f > 0.21) return 1;
    return 0;
}
