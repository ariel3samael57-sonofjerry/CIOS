#include "cios_report.h"

void kraken_drawdown_heatmap(const session_t *s, uint8_t *map, size_t n) {
    if (!s || !map || n == 0) return;
    double peak = s->equity[0];
    for (size_t i = 0; i < n && i < s->len; i++) {
        if (s->equity[i] > peak) peak = s->equity[i];
        double dd = (peak - s->equity[i]) / peak * 100.0;
        map[i] = (uint8_t)(dd > 255 ? 255 : dd);
    }
}
#include <stdint.h>

uint64_t kraken_drawdown_duration(uint64_t peak_ts, uint64_t trough_ts) {
    if (trough_ts <= peak_ts) return 0;
    return trough_ts - peak_ts;
}
