#include <stdint.h>

typedef struct {
    double peak;
    double max_dd;
} max_dd_t;

static inline void max_dd_init(max_dd_t *t) {
    t->peak = 0.0;
    t->max_dd = 0.0;
}

static inline double max_dd_update(max_dd_t *t, double equity) {
    if (equity > t->peak) t->peak = equity;
    double dd = (t->peak - equity) / t->peak;
    if (dd > t->max_dd) t->max_dd = dd;
    return t->max_dd;
}
