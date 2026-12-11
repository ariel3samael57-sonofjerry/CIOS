#include <stdint.h>

uint64_t max_drawdown_duration(const uint64_t *equity, size_t n) {
    uint64_t peak = 0, dur = 0, max_dur = 0;
    for (size_t i = 0; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        else if ((peak - equity[i]) > 0 && ++dur > max_dur) max_dur = dur;
    }
    return max_dur;
}
