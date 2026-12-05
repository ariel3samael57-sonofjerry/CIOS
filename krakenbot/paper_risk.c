#include <stdint.h>

uint64_t paper_risk_max_drawdown_duration(const int64_t *equity, size_t n) {
    uint64_t max_dur = 0, cur_dur = 0;
    for (size_t i = 1; i < n; i++) {
        if (equity[i] < equity[i-1]) cur_dur++; else { if (cur_dur > max_dur) max_dur = cur_dur; cur_dur = 0; }
    }
    return (cur_dur > max_dur) ? cur_dur : max_dur;
}
