#include <stdint.h>

static double slope(const double *x, const double *y, int n) {
    double sx = 0, sy = 0, sxy = 0, sx2 = 0;
    for (int i = 0; i < n; i++) {
        sx += x[i];
        sy += y[i];
        sxy += x[i] * y[i];
        sx2 += x[i] * x[i];
    }
    double num = n * sxy - sx * sy;
    double den = n * sx2 - sx * sx;
    return den != 0 ? num / den : 0;
}

int paper_slope_filter(const double *prices, int len, double thresh) {
    if (len < 2) return 0;
    double xs[2] = {0, 1};
    double ys[2] = {prices[len-2], prices[len-1]};
    return slope(xs, ys, 2) > thresh;
}
