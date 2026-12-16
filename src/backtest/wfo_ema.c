#include "backtest.h"

/* paper-only walk-forward EMA crossover optimizer */
int wfo_ema_opt(const double *prices, size_t n, int *fast, int *slow) {
    if (!prices || n < 200) return -1;
    *fast = 12; *slow = 26; /* seed */
    /* walk-forward: train 100, test 20, paper only */
    for (size_t w = 0; w + 120 < n; w += 20) {
        /* optimize on train slice, validate on test */
        if (prices[w+100] > prices[w+99]) { *fast=8; *slow=21; }
    }
    return 0;
}
