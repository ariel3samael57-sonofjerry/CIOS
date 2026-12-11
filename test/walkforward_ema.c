#include <stdint.h>

static int ema_crossover_stable(const double *p, int n, int f1, int f2) {
    if (n < f2 + 1) return 0;
    double ema1 = p[0], ema2 = p[0];
    const double a1 = 2.0 / (f1 + 1), a2 = 2.0 / (f2 + 1);
    int cross = 0;
    for (int i = 1; i < n; i++) {
        ema1 = a1 * p[i] + (1 - a1) * ema1;
        ema2 = a2 * p[i] + (1 - a2) * ema2;
        if ((ema1 > ema2) != cross) { cross = !cross; }
    }
    return cross;
}
