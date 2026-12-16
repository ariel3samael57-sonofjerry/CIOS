#include <math.h>

static double mean(const double *v, int n) {
    double s = 0.0; for (int i = 0; i < n; i++) s += v[i]; return s / n;
}

double r2_trend(const double *x, const double *y, int n) {
    if (n < 2) return 0.0;
    double mx = mean(x, n), my = mean(y, n);
    double ssxx = 0.0, ssyy = 0.0, ssxy = 0.0;
    for (int i = 0; i < n; i++) {
        double dx = x[i] - mx, dy = y[i] - my;
        ssxx += dx * dx; ssyy += dy * dy; ssxy += dx * dy;
    }
    if (ssxx == 0.0 || ssyy == 0.0) return 0.0;
    double r = ssxy / sqrt(ssxx * ssyy);
    return r * r;
}
