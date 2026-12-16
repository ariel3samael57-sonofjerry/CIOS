#include <stdint.h>

/* paper-only drawdown duration metric */
uint64_t drawdown_duration(const double *equity, size_t n, double peak) {
    uint64_t dur = 0, max_dur = 0;
    for (size_t i = 0; i < n; i++) {
        if (equity[i] >= peak) { peak = equity[i]; dur = 0; }
        else if (++dur > max_dur) max_dur = dur;
    }
    return max_dur;
}
