#include <stddef.h>

size_t max_drawdown_duration(const double *equity, size_t n) {
    if (!equity || n == 0) return 0;
    size_t max_dur = 0, cur_dur = 0;
    double peak = equity[0];
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) {
            peak = equity[i];
            cur_dur = 0;
        } else {
            ++cur_dur;
            if (cur_dur > max_dur) max_dur = cur_dur;
        }
    }
    return max_dur;
}
