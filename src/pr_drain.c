#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint32_t quota_limit;
    uint32_t quota_used;
    uint32_t backlog_size;
    uint32_t processed;
    bool quota_exhausted;
} PrDrainState;

void pr_drain_init(PrDrainState *s, uint32_t quota_limit, uint32_t backlog_size) {
    s->quota_limit = quota_limit;
    s->quota_used = 0;
    s->backlog_size = backlog_size;
    s->processed = 0;
    s->quota_exhausted = false;
}

uint32_t pr_drain_tick(PrDrainState *s) {
    if (s->quota_exhausted || s->processed >= s->backlog_size) {
        return 0;
    }

    uint32_t remaining_quota = s->quota_limit - s->quota_used;
    uint32_t remaining_backlog = s->backlog_size - s->processed;

    uint32_t batch_size = remaining_quota < remaining_backlog ? remaining_quota : remaining_backlog;

    if (batch_size == 0) {
        s->quota_exhausted = true;
        return 0;
    }

    s->quota_used += batch_size;
    s->processed += batch_size;

    if (s->quota_used >= s->quota_limit) {
        s->quota_exhausted = true;
    }

    return batch_size;
}

bool pr_drain_complete(const PrDrainState *s) {
    return s->processed >= s->backlog_size;
}
