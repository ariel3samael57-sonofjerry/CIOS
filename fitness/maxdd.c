#include <stdint.h>

typedef struct {
    double peak;
    double max_dd;
} maxdd_t;

static void maxdd_init(maxdd_t *t) {
    t->peak = 0.0;
    t->max_dd = 0.0;
}

static void maxdd_update(maxdd_t *t, double v) {
    if (v > t->peak) t->peak = v;
    double dd = t->peak > 0.0 ? (t->peak - v) / t->peak : 0.0;
    if (dd > t->max_dd) t->max_dd = dd;
}
