#include <stdint.h>

static double mean_dev(const double *x, double m, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += (x[i] > m ? x[i] - m : m - x[i]);
    return s / n;
}

double cci_filter(const double *tp, int period) {
    if (period < 1) return 0.0;
    double sum = 0.0;
    for (int i = 0; i < period; i++) sum += tp[i];
    double sma = sum / period;
    double md = mean_dev(tp, sma, period);
    return md > 0.0 ? (tp[period-1] - sma) / (0.015 * md) : 0.0;
}
