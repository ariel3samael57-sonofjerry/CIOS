#include <stdint.h>

typedef struct {
    double peak;
    double max_dd;
} dd_t;

static void dd_init(dd_t *d) { d->peak = 0.0; d->max_dd = 0.0; }

static void dd_update(dd_t *d, double equity) {
    if (equity > d->peak) d->peak = equity;
    double dd = d->peak > 0.0 ? (d->peak - equity) / d->peak : 0.0;
    if (dd > d->max_dd) d->max_dd = dd;
}

double dd_rolling_max(double *eq, size_t n) {
    dd_t d; dd_init(&d);
    for (size_t i = 0; i < n; i++) dd_update(&d, eq[i]);
    return d.max_dd;
}
