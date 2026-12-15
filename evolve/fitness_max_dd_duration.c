#include <stddef.h>

/* paper-only; no mainnet, no keys */
double max_drawdown_duration(const double *equity, size_t n) {
    if (!equity || n < 2) return 0.0;
    double peak = equity[0];
    double max_dur = 0.0, cur_dur = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) {
            peak = equity[i];
            cur_dur = 0.0;
        } else {
            cur_dur += 1.0;
            if (cur_dur > max_dur) max_dur = cur_dur;
        }
    }
    return max_dur;
}
