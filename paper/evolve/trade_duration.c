#include "cios_stats.h"

void paper_evolve_trade_duration_report(uint64_t *durations, size_t n) {
    if (!durations || n == 0) return;
    uint64_t bins[8] = {0};
    for (size_t i = 0; i < n; i++) {
        size_t b = durations[i] / 1000;
        if (b > 7) b = 7;
        bins[b]++;
    }
    cios_stats_export("paper.trade.duration", bins, 8);
}
