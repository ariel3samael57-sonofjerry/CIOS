#include <stddef.h>
double cmf(const double *h, const double *l, const double *c, const double *v, int n, int len) {
    if (n <= 0 || len < n) return 0.0;
    double num = 0.0, den = 0.0;
    for (int i = len - n; i < len; ++i) {
        double m = ((c[i] - l[i]) - (h[i] - c[i])) / (h[i] - l[i] + 1e-12);
        num += m * v[i];
        den += v[i];
    }
    return den > 0.0 ? num / den : 0.0;
}
