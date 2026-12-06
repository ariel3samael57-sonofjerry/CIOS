#include <stdint.h>

/* paper-only Kelly simulator under risk limit */
double kelly_position(double p, double b, double equity, double max_risk) {
    if (p <= 0.0 || p >= 1.0 || b <= 0.0 || equity <= 0.0 || max_risk <= 0.0)
        return 0.0;
    double f = (p * (b + 1.0) - 1.0) / b;
    if (f < 0.0) f = 0.0;
    if (f > max_risk) f = max_risk;
    return equity * f;
}
