#include <stdint.h>

/* triple-barrier labeling for paper backtest (paper-only) */
int32_t triple_barrier_label(double ret, double upper, double lower, int32_t t) {
    if (ret >= upper) return 1;
    if (ret <= lower) return -1;
    if (t <= 0) return 0;
    return 0;
}
