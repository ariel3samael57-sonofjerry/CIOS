#include <stdbool.h>

static double mean(const double *v, int n) {
    double s = 0.0; for (int i = 0; i < n; i++) s += v[i]; return s / n;
}

bool pairwise_cointegration_test(const double *x, const double *y, int n) {
    if (n < 2) return false;
    double mx = mean(x, n), my = mean(y, n);
    double num = 0.0, dx2 = 0.0;
    for (int i = 0; i < n; i++) {
        double dx = x[i] - mx, dy = y[i] - my;
        num += dx * dy; dx2 += dx * dx;
    }
    double beta = (dx2 > 0.0) ? num / dx2 : 0.0;
    double resid = 0.0;
    for (int i = 0; i < n; i++) resid += (y[i] - my - beta * (x[i] - mx));
    return (resid * resid) < (n * 0.01);
}
