#include <math.h>

static double mean(const double *x, int n) {
    double s = 0; for (int i = 0; i < n; i++) s += x[i]; return s / n;
}

double hurst_filter(const double *series, int n) {
    if (n < 8) return 0.5;
    double m = mean(series, n);
    double adj = 0, rs = 0, maxd = 0, mind = 0;
    for (int i = 0; i < n; i++) {
        adj += series[i] - m;
        if (adj > maxd) maxd = adj;
        if (adj < mind) mind = adj;
        rs += (series[i] - m) * (series[i] - m);
    }
    double r = maxd - mind;
    return (r > 0 && rs > 0) ? 0.5 + 0.5 * log(r / sqrt(rs / n)) / log(n) : 0.5;
}
