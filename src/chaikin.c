#include <stdint.h>

/* paper-only Chaikin money flow; no live keys/orders */
double cios_chaikin_mf(const double *h, const double *l, const double *c,
                       const double *v, int p, int n) {
    if (p < 1 || n < p) return 0.0;
    double num = 0.0, den = 0.0;
    for (int i = n - p; i < n; ++i) {
        double mfm = ((c[i] - l[i]) - (h[i] - c[i])) / (h[i] - l[i]);
        if (h[i] == l[i]) mfm = 0.0;
        num += mfm * v[i];
        den += v[i];
    }
    return den > 0.0 ? num / den : 0.0;
}
