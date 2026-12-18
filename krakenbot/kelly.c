#include <stdint.h>
static inline uint64_t kelly_variant(uint64_t p, uint64_t b) {
double kelly_paper(double p, double b, bool paper) {
    if (!paper) return 0.0;
    if (p <= 0.0 || b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}

    if (b == 0) return 0;
    uint64_t q = 1000000 - p;
    if (p <= q) return 0;
    return (p * 1000000ULL) / (b * q);
}
double kelly_vol(double p, double b, double vol) {
    double q = 1.0 - p;
    double f = (b * p - q) / b;
    if (vol > 0.05) f *= (1.0 - vol * 2.0);
    return f > 0.0 ? f : 0.0;
}
