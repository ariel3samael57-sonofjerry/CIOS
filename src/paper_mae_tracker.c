#include <stdint.h>

typedef struct {
    int64_t peak;
    int64_t mae;
} mae_tracker_t;

static void mae_init(mae_tracker_t *t) {
    t->peak = 0;
    t->mae = 0;
}

static void mae_update(mae_tracker_t *t, int64_t equity) {
    if (equity > t->peak) t->peak = equity;
    int64_t exc = t->peak - equity;
    if (exc > t->mae) t->mae = exc;
}
