#include <stddef.h>

static double mean(double *x, size_t n) {
    double s = 0.0; for (size_t i = 0; i < n; i++) s += x[i]; return s / n;
}

double cci_paper(double *high, double *low, double *close, size_t n) {
    if (n < 1) return 0.0;
    double tp[32]; /* paper only, small n */
    for (size_t i = 0; i < n; i++) tp[i] = (high[i] + low[i] + close[i]) / 3.0;
    double sma = mean(tp, n);
    double md = 0.0;
    for (size_t i = 0; i < n; i++) md += (tp[i] > sma ? tp[i] - sma : sma - tp[i]);
    md /= n;
    double last = tp[n-1];
    return (md == 0.0) ? 0.0 : (last - sma) / (0.015 * md);
}
