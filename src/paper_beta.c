#include <stddef.h>

static double covar(const double *x, const double *y, size_t n) {
    double sx = 0, sy = 0, sxy = 0;
    for (size_t i = 0; i < n; ++i) { sx += x[i]; sy += y[i]; sxy += x[i]*y[i]; }
    double m = n; return (sxy - sx*sy/m) / (m > 1 ? m-1 : 1);
}

double rolling_beta(const double *asset, const double *market, size_t len, size_t win) {
    if (len < win || win < 2) return 0.0;
    double va = 0, vm = 0;
    for (size_t i = len-win; i < len; ++i) {
        va += asset[i]; vm += market[i];
    }
    double mx = va / win, my = vm / win;
    double c = 0, v = 0;
    for (size_t i = len-win; i < len; ++i) {
        double da = asset[i]-mx, dm = market[i]-my;
        c += da*dm; v += dm*dm;
    }
    return v > 0 ? c/v : 0.0;
}
