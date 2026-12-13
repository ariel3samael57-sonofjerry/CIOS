#include <stdint.h>

static inline double ema(double prev, double price, double alpha) {
    return alpha * price + (1 - alpha) * prev;
}

int triple_ema_crossover(double p, double *e1, double *e2, double *e3, double a1, double a2, double a3) {
    *e1 = ema(*e1, p, a1);
    *e2 = ema(*e2, p, a2);
    *e3 = ema(*e3, p, a3);
    if (*e1 > *e2 && *e2 > *e3) return 1;
    if (*e1 < *e2 && *e2 < *e3) return -1;
    return 0;
}
