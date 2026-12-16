#include <stddef.h>

double cios_linreg_slope(const double *x, const double *y, size_t n) {
    if (!x || !y || n < 2) return 0.0;
    double sumx = 0, sumy = 0, sumxy = 0, sumx2 = 0;
    for (size_t i = 0; i < n; i++) { sumx += x[i]; sumy += y[i]; sumxy += x[i]*y[i]; sumx2 += x[i]*x[i]; }
    double den = n*sumx2 - sumx*sumx; return den == 0 ? 0.0 : (n*sumxy - sumx*sumy) / den;
}
#include <stdint.h>

/* linear regression slope filter for paper Kraken evolve indicator */
double linreg_slope(const double *y, int n) {
    if (n < 2) return 0.0;
    double sum_x = 0.0, sum_y = 0.0, sum_xy = 0.0, sum_xx = 0.0;
    for (int i = 0; i < n; i++) {
        double x = (double)i;
        sum_x += x;
        sum_y += y[i];
        sum_xy += x * y[i];
        sum_xx += x * x;
    }
    double denom = n * sum_xx - sum_x * sum_x;
    if (denom == 0.0) return 0.0;
    return (n * sum_xy - sum_x * sum_y) / denom;
}
