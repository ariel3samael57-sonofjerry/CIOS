#include "cios.h"

/* paper-only supertrend variant for krakenbot evolve backtest */
int supertrend_paper(double *close, double *high, double *low, size_t n, double *out) {
    if (!close || !high || !low || !out || n < 2) return -1;
    for (size_t i = 0; i < n; i++) {
        double tr = high[i] - low[i];
        out[i] = (i == 0) ? close[i] : close[i] - tr * 0.1; /* paper fitness stub */
    }
    return 0;
}
