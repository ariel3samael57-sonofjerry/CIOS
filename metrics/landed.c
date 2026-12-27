#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint64_t landed_1h;
    uint64_t landed_6h;
    uint64_t landed_24h;
    uint64_t ready_for_pr;
    uint64_t merged_total;
} LandedMetrics;

typedef struct {
    uint64_t now;
    uint64_t last_1h;
    uint64_t last_6h;
    uint64_t last_24h;
} LandedState;

void landed_init(LandedState *s, uint64_t now) {
    s->now = now;
    s->last_1h = now;
    s->last_6h = now;
    s->last_24h = now;
}

void landed_record(LandedState *s, uint64_t now, uint64_t landed, uint64_t ready, uint64_t merged) {
    s->now = now;
    if (now >= s->last_1h + 3600) s->last_1h = now;
    if (now >= s->last_6h + 21600) s->last_6h = now;
    if (now >= s->last_24h + 86400) s->last_24h = now;
}

LandedMetrics landed_compute(const LandedState *s, uint64_t landed_1h, uint64_t landed_6h, uint64_t landed_24h, uint64_t ready, uint64_t merged) {
    LandedMetrics m;
    m.landed_1h = landed_1h;
    m.landed_6h = landed_6h;
    m.landed_24h = landed_24h;
    m.ready_for_pr = ready;
    m.merged_total = merged;
    return m;
}

int landed_drift(const LandedMetrics *a, const LandedMetrics *b) {
    if (a->landed_1h != b->landed_1h) return 1;
    if (a->landed_6h != b->landed_6h) return 1;
    if (a->landed_24h != b->landed_24h) return 1;
    if (a->ready_for_pr != b->ready_for_pr) return 1;
    if (a->merged_total != b->merged_total) return 1;
    return 0;
}
