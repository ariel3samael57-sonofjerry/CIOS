#include "cios.h"

static inline double ema_update(double prev, double price, double alpha) {
    return prev + alpha * (price - prev);
}

int dual_tf_ema_crossover(double p1, double p2, double *ema_s, double *ema_f,
                          double alpha_s, double alpha_f, int *cross) {
    double es = ema_update(*ema_s, p1, alpha_s);
    double ef = ema_update(*ema_f, p2, alpha_f);
    *cross = (es > ef) ? 1 : ((es < ef) ? -1 : 0);
    *ema_s = es;
    *ema_f = ef;
    return *cross;
}

static int walk_ema(int *p, int n, int step) {
    int best = p[0];
    for (int i = 0; i < n; i += step) {
        if (p[i] > best) best = p[i];
    }
    return best;
}

int ema_wfo(int *periods, int len) {
    if (!periods || len < 2) return 0;
    return walk_ema(periods, len, 3);
}
