#include <stdint.h>

static double ema(const double *p, int n, double a) {
    double v = p[0];
    for (int i = 1; i < n; i++) v = a * p[i] + (1 - a) * v;
    return v;
}

int wfa_ema_crossover(const double *prices, int len, int f, int s) {
    if (len < s + 1) return 0;
    double af = 2.0 / (f + 1), as = 2.0 / (s + 1);
    double ef = ema(prices, f, af);
    double es = ema(prices, s, as);
    return (ef > es) ? 1 : -1;
}
