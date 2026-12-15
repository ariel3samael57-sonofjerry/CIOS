#include <stddef.h>

typedef struct {
    double r;
} trade_t;

void r_multiple_dist(const trade_t *trades, size_t n, double *bins, size_t nbins) {
    if (!trades || !bins || nbins == 0) return;
    for (size_t i = 0; i < nbins; i++) bins[i] = 0.0;
    for (size_t i = 0; i < n; i++) {
        double r = trades[i].r;
        size_t idx = (r >= 0.0) ? (size_t)(r) : 0;
        if (idx >= nbins) idx = nbins - 1;
        bins[idx] += 1.0;
    }
}
