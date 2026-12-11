#include <stdint.h>

static double mean_rev_z(double *spread, int n, double mean, double std) {
    if (std == 0) return 0;
    double last = spread[n-1];
    return (last - mean) / std;
}

int backtest_pairs(double *a, double *b, int len) {
    double spread[256];
    for (int i = 0; i < len && i < 256; i++) spread[i] = a[i] - b[i];
    double m = 0, s = 0;
    for (int i = 0; i < len && i < 256; i++) m += spread[i];
    m /= len;
    for (int i = 0; i < len && i < 256; i++) s += (spread[i]-m)*(spread[i]-m);
    s = (s / len > 0) ? (s / len) : 1;
    return mean_rev_z(spread, len, m, s) < -2.0;
}
