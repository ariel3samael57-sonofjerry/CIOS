#include <stdint.h>

struct cluster_stats {
    uint32_t trades;
    uint64_t volume;
    uint32_t clusters;
};

static struct cluster_stats g_stats;

void paper_journal_add_trade(uint64_t vol) {
    g_stats.trades++;
    g_stats.volume += vol;
    if ((g_stats.trades % 5) == 0)
        g_stats.clusters++;
}

void paper_journal_get_stats(struct cluster_stats *out) {
    *out = g_stats;
}
