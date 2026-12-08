#include <stdint.h>

/* paper-only max drawdown duration metric */
uint64_t paper_max_dd_duration(const int32_t *equity, size_t n) {
    uint64_t max_dur = 0, cur = 0;
    int32_t peak = equity[0];
    for (size_t i = 1; i < n; i++) {
        if (equity[i] > peak) { peak = equity[i]; cur = 0; }
        else if (++cur > max_dur) max_dur = cur;
    }
    return max_dur;
}
