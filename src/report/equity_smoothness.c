#include <stdint.h>

static double variance(const double *r, int n) {
    double m = 0.0, v = 0.0;
    for (int i = 0; i < n; i++) m += r[i];
    m /= n;
    for (int i = 0; i < n; i++) {
        double d = r[i] - m;
        v += d * d;
    }
    return v / n;
}

int compare_smoothness(const double *curves, int n_curves, int len, double *scores) {
    for (int c = 0; c < n_curves && c < 100; c++) {
        scores[c] = variance(curves + c * len, len);
    }
    return n_curves > 100 ? 100 : n_curves;
}
