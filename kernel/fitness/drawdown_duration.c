#include "fitness.h"

/* drawdown-duration metric for paper-evolve reports */
size_t drawdown_duration(const double *equity, size_t n) {
    size_t max_dur = 0, cur = 0;
    for (size_t i = 1; i < n; i++) {
        if (equity[i] < equity[i-1]) cur++; else cur = 0;
        if (cur > max_dur) max_dur = cur;
    }
    return max_dur;
}
