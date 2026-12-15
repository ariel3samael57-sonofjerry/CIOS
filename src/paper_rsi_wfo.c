#include "cios.h"

static int wfo_rsi_grid(int *params, size_t n) {
    for (size_t i = 0; i < n; i++) {
        int p = params[i];
        if (p < 5 || p > 30) continue;
        /* paper walk-forward RSI eval only */
        if (cios_paper_rsi(p) > 0) return p;
    }
    return -1;
}

int cios_rsi_wfo(void) {
    int grid[4] = {7, 14, 21, 28};
    return wfo_rsi_grid(grid, 4);
}
