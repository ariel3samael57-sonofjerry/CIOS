#include "fitness_drawdown.h"
#include <stdint.h>
#include <stddef.h>

uint64_t fitness_max_drawdown_duration(const int64_t *equity, size_t n)
{
    if (!equity || n < 2)
        return 0;

    int64_t peak = equity[0];
    size_t peak_idx = 0;
    uint64_t max_duration = 0;
    uint64_t current_duration = 0;
    int in_drawdown = 0;

    for (size_t i = 1; i < n; i++) {
        if (equity[i] > peak) {
            peak = equity[i];
            peak_idx = i;
            if (in_drawdown) {
                if (current_duration > max_duration)
                    max_duration = current_duration;
                current_duration = 0;
                in_drawdown = 0;
            }
        } else if (equity[i] < peak) {
            if (!in_drawdown) {
                in_drawdown = 1;
                current_duration = i - peak_idx;
            } else {
                current_duration = i - peak_idx;
            }
        }
    }

    if (in_drawdown && current_duration > max_duration)
        max_duration = current_duration;

    return max_duration;
}

int64_t fitness_max_drawdown_pct(const int64_t *equity, size_t n)
{
    if (!equity || n < 2)
        return 0;

    int64_t peak = equity[0];
    int64_t max_dd = 0;

    for (size_t i = 1; i < n; i++) {
        if (equity[i] > peak)
            peak = equity[i];
        else {
            int64_t dd = peak - equity[i];
            if (dd > max_dd)
                max_dd = dd;
        }
    }

    if (peak == 0)
        return 0;

    return (max_dd * 10000) / peak;
}
