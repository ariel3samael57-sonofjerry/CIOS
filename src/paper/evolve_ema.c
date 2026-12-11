#include "cios.h"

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
