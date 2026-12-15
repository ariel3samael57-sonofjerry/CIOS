#include <stdint.h>

static double hurst_rs(const double *x, int n) {
    double mean = 0.0;
    for (int i = 0; i < n; i++) mean += x[i];
    mean /= n;
    double cum = 0.0, maxc = 0.0, minc = 0.0;
    for (int i = 0; i < n; i++) {
        cum += x[i] - mean;
        if (cum > maxc) maxc = cum;
        if (cum < minc) minc = cum;
    }
    double R = maxc - minc;
    double S = 0.0;
    for (int i = 0; i < n; i++) {
        double d = x[i] - mean; S += d * d;
    }
    S = (S / n > 0.0) ? __builtin_sqrt(S / n) : 1.0;
    return (R > 0.0 && S > 0.0) ? (R / S) / __builtin_log(n) : 0.5;
}
#include <stddef.h>

static double mean(const double *x, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += x[i];
    return s / n;
}

double hurst_estimator(const double *series, size_t len) {
    if (len < 2) return 0.5;
    double m = mean(series, len);
    double adj = 0.0, rs = 0.0, maxd = 0.0, mind = 0.0;
    for (size_t i = 0; i < len; i++) {
        adj += series[i] - m;
        if (adj > maxd) maxd = adj;
        if (adj < mind) mind = adj;
        rs += (series[i] - m) * (series[i] - m);
    }
    double r = maxd - mind;
    return (r > 0 && rs > 0) ? 0.5 + 0.5 * (r / (len * rs)) : 0.5;
}
