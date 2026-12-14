#include <stdbool.h>
static double adx_slope(double adx[], int n) {
    if (n < 2) return 0.0;
    return (adx[n-1] - adx[n-2]) / 1.0;
}
bool paper_regime_ok(double adx[], int n, double thresh) {
    double s = adx_slope(adx, n);
    return s > thresh;
}
