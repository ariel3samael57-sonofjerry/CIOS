#include <stddef.h>

size_t drawdown_duration(const double *equity, size_t n) {
    if (!equity || n < 2) return 0;
    size_t max_d = 0, cur = 0;
    double peak = equity[0];
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        else if ((peak - equity[i]) > 0) { ++cur; if (cur > max_d) max_d = cur; }
        else cur = 0;
    }
    return max_d;
}
