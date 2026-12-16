#include <math.h>

static double cci_filter(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}

int evolve_apply_cci(double *series, size_t n, double threshold) {
    if (!series || n < 20) return 0;
    double tp = series[n-1];
    double sma = 0.0, md = 0.0;
    for (size_t i = n-20; i < n; ++i) sma += series[i];
    sma /= 20.0;
    for (size_t i = n-20; i < n; ++i) md += fabs(series[i] - sma);
    md /= 20.0;
    double cci = cci_filter(tp, sma, md);
    return (cci > threshold || cci < -threshold) ? 1 : 0;
}
