#include <stddef.h>

double paper_chaikin(const double *h, const double *l, const double *c,
                     const double *v, int n, int len) {
    if (n <= 0 || len < n) return 0.0;
    double num = 0.0, den = 0.0;
    for (int i = len - n; i < len; ++i) {
        double hl = h[i] - l[i];
        double mfm = (hl == 0.0) ? 0.0 :
                     (((c[i] - l[i]) - (h[i] - c[i])) / hl);
        num += mfm * v[i];
        den += v[i];
    }
    return (den == 0.0) ? 0.0 : (num / den);
}
