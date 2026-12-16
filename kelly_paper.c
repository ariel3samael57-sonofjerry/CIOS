#include <stdint.h>

/* paper-only Kelly fractional-f variant; no mainnet, no keys */
double kelly_frac_paper(double p, double b, double frac) {
    if (p <= 0.0 || p >= 1.0 || b <= 0.0 || frac <= 0.0) return 0.0;
    double q = 1.0 - p;
    double f = (b * p - q) / b;
    if (f < 0.0) return 0.0;
    if (f > 1.0) f = 1.0;
    return f * frac;
}
