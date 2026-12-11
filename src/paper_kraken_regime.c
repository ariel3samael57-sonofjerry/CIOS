#include <stdint.h>

static double hurst(double *x, int n) {
    if (n < 8) return 0.5;
    double mean = 0.0;
    for (int i = 0; i < n; i++) mean += x[i];
    mean /= n;
    double adj = 0.0, rs = 0.0, std = 0.0;
    for (int i = 0; i < n; i++) {
        adj += x[i] - mean;
        if (adj > rs) rs = adj;
        if (adj < -rs) rs = -adj;
        std += (x[i] - mean) * (x[i] - mean);
    }
    std = (std / n > 0) ? std / n : 1e-9;
    return rs / (n * std);
}

int regime_filter(double *win, int len) {
    double h = hurst(win, len);
    return (h > 0.5) ? 1 : 0;
}
