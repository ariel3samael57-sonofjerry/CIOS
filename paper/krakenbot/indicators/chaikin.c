#include <stddef.h>

double cmf(const double *h, const double *l, const double *c,
           const double *v, size_t n, size_t len) {
    if (!h || !l || !c || !v || n == 0 || len < n) return 0.0;
    double num = 0.0, den = 0.0;
    for (size_t i = len - n; i < len; ++i) {
        double m = h[i] - l[i];
        double mf = (m == 0.0) ? 0.0 : (((c[i] - l[i]) - (h[i] - c[i])) / m) * v[i];
        num += mf;
        den += v[i];
    }
    return (den == 0.0) ? 0.0 : num / den;
}
