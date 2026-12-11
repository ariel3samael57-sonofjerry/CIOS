#include <stdint.h>

static double rsi_mean_rev(const double *p, int n, int period) {
    if (n < period + 1) return 0.0;
    double gain = 0.0, loss = 0.0;
    for (int i = 1; i <= period; i++) {
        double d = p[i] - p[i-1];
        if (d > 0) gain += d; else loss -= d;
    }
    double rs = (loss == 0.0) ? 100.0 : gain / loss;
    double rsi = 100.0 - 100.0 / (1.0 + rs);
    return (rsi < 30.0) ? 1.0 : (rsi > 70.0) ? -1.0 : 0.0;
}
