#include <stdint.h>

static double mean_dev(const double *x, int n, double m) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += (x[i] > m ? x[i] - m : m - x[i]);
    return s / n;
}

double cci(const double *tp, int len, double sma) {
    if (len < 1) return 0.0;
    double md = mean_dev(tp, len, sma);
    if (md == 0.0) return 0.0;
    return (tp[len-1] - sma) / (0.015 * md);
}
