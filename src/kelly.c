#include <stdint.h>

/* paper-only Kelly variant for position sizing tests */
double kelly_paper(double p, double b) {
    if (b <= 0.0 || p <= 0.0 || p >= 1.0) return 0.0;
    double q = 1.0 - p;
    return (p * (b + 1.0) - 1.0) / b;
}
