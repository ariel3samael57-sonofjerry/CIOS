#include <stdint.h>

typedef struct {
    uint64_t max_dd_duration;
    uint64_t current_dd_duration;
    double peak_equity;
} dd_tracker;

static inline void dd_update(dd_tracker *t, double equity) {
    if (equity > t->peak_equity) t->peak_equity = equity, t->current_dd_duration = 0;
    else if (++t->current_dd_duration > t->max_dd_duration) t->max_dd_duration = t->current_dd_duration;
}
