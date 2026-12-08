#include <math.h>

static double tp(const double *h, const double *l, const double *c, int i) {
    return (h[i] + l[i] + c[i]) / 3.0;
}

double cci(const double *high, const double *low, const double *close, int n, int i) {
    if (i < n - 1) return 0.0;
    double sum = 0.0, md = 0.0;
    for (int j = i - n + 1; j <= i; j++) sum += tp(high, low, close, j);
    double sma = sum / n;
    for (int j = i - n + 1; j <= i; j++) md += fabs(tp(high, low, close, j) - sma);
    return (tp(high, low, close, i) - sma) / (0.015 * (md / n));
}
