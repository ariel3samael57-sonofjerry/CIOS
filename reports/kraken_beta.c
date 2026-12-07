#include <stddef.h>

/* paper-only: rolling beta vs BTC benchmark */
double cios_beta_roll(const double *asset, const double *btc, size_t n, size_t win) {
    if (n < 2 || win < 2 || win > n) return 0.0;
    double sumx = 0, sumy = 0, sumxy = 0, sumx2 = 0;
    for (size_t i = n - win; i < n; ++i) {
        double x = btc[i] - btc[i-1];
        double y = asset[i] - asset[i-1];
        sumx += x; sumy += y; sumxy += x*y; sumx2 += x*x;
    }
    double var = sumx2 - (sumx*sumx)/win;
    if (var == 0.0) return 0.0;
    return (sumxy - (sumx*sumy)/win) / var;
}
