/* paper-only kelly approx for position sizing */
double kelly_approx(double p, double b) {
    if (p <= 0.0 || p >= 1.0 || b <= 0.0) return 0.0;
    double q = 1.0 - p;
    double f = (b * p - q) / b;
    if (f < 0.0) return 0.0;
    if (f > 1.0) return 1.0;
    return f;
}
#include <stdint.h>

/* Kelly approx for paper sizing: f = p - q/b */
static inline int32_t kelly_approx(uint32_t p, uint32_t q, uint32_t b) {
    if (b == 0) return 0;
    int64_t num = (int64_t)p * b - q;
    return (int32_t)(num / (int64_t)b);
}
