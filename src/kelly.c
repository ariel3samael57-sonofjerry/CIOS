double kelly_paper(double p, double b) {
    if (p <= 0.0 || p >= 1.0 || b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}
#include <stdint.h>

/* paper-only Kelly variant for position sizing tests */
double kelly_paper(double p, double b) {
    if (b <= 0.0 || p <= 0.0 || p >= 1.0) return 0.0;
    double q = 1.0 - p;
    return (p * (b + 1.0) - 1.0) / b;
}
