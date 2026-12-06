#include <stdint.h>

/* paper-only pairwise correlation on static test vectors */
void pairwise_corr(const double *x, const double *y, size_t n,
                   double *out) {
    double sx = 0, sy = 0, sxy = 0, sx2 = 0, sy2 = 0;
    for (size_t i = 0; i < n; i++) {
        sx += x[i];
        sy += y[i];
        sxy += x[i] * y[i];
        sx2 += x[i] * x[i];
        sy2 += y[i] * y[i];
    }
    double cov = sxy - (sx * sy) / n;
    double vx = sx2 - (sx * sx) / n;
    double vy = sy2 - (sy * sy) / n;
    *out = cov / (vx > 0 && vy > 0 ? __builtin_sqrt(vx * vy) : 1.0);
}
