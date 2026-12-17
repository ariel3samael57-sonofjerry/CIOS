#include <stdint.h>
/* paper-only Kelly variant; no live */
int64_t kelly_paper(double p, double b) {
    if (p <= 0.0 || p >= 1.0 || b <= 0.0) return 0;
    double f = p - (1.0 - p) / b;
    if (f < 0.0) f = 0.0;
    if (f > 0.25) f = 0.25; /* paper cap */
    return (int64_t)(f * 10000.0);
}
/* paper-only kelly variant */
double kelly_paper(double p, double b) {
    if (p <= 0.0 || b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    if (f < 0.0) return 0.0;
    if (f > 1.0) return 1.0;
    return f;
}
