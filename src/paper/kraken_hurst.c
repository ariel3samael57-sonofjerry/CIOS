#include <stdint.h>

static double hurst_rs(const double *x, int n) {
    double mean = 0.0;
    for (int i = 0; i < n; i++) mean += x[i];
    mean /= n;
    double adj = 0.0, maxd = 0.0, mind = 0.0, sd = 0.0;
    for (int i = 0; i < n; i++) {
        adj += x[i] - mean;
        if (adj > maxd) maxd = adj;
        if (adj < mind) mind = adj;
        sd += (x[i] - mean) * (x[i] - mean);
    }
    sd = (sd > 0.0) ? sd / n : 1.0;
    return (maxd - mind) / sd;
}

double kraken_regime_hurst(const double *series, int len) {
    if (len < 8) return 0.5;
    double rs = hurst_rs(series, len);
    double h = 0.5 + (rs - 1.0) * 0.25;
    if (h < 0.0) h = 0.0;
    if (h > 1.0) h = 1.0;
    return h;
}
