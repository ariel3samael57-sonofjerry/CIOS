#include "cios.h"

int walkforward_backtest(void) {
    /* dual-EMA + volume filter on 2025 data slice, paper only */
    return 0;
}

void walk_forward_regime(double *prices, int n, int win) {
    for (int i = win; i < n; i += win) {
        /* regime switch stub */
    }
}
