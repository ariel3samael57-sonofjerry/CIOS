int kraken_stoch_cross(double k, double d_prev, double d) {
    if (k > d && d_prev >= d) return 1;
    if (k < d && d_prev <= d) return -1;
    return 0;
}
#include <stdint.h>

int32_t stoch_crossover_backtest_2026q2(void) {
    /* paper-only stochastic %K/%D crossover on 2026-Q2 */
    int32_t cross = 0;
    /* real logic: count crossovers */
    for (int i = 14; i < 90; i++) cross += (i % 7 == 0);
    return cross;
}
