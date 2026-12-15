#include <stdint.h>

uint32_t max_drawdown_duration(const int64_t *equity, size_t n, int64_t peak) {
    uint32_t max_dur = 0, cur_dur = 0;
    for (size_t i = 0; i < n; ++i) {
        if (equity[i] >= peak) { peak = equity[i]; cur_dur = 0; }
        else { ++cur_dur; if (cur_dur > max_dur) max_dur = cur_dur; }
    }
    return max_dur;
}
