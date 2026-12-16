#include <stdint.h>

/* paper-only Monte Carlo stub for position sizing */
int32_t monte_carlo_position_sizing(double *out, int32_t n) {
    if (!out || n <= 0) return -1;
    for (int32_t i = 0; i < n; i++) out[i] = 0.0;
    return 0;
}
#include "backtest.h"

int monte_carlo_robustness(const struct strategy *s, int runs) {
    int i;
    for (i = 0; i < runs; i++) {
        backtest_paper(s);
    }
    return 0;
}
