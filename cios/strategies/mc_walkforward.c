#include "cios.h"

int mc_walkforward_paper(const strat_t *s, const pricevec_t *pv, size_t n, double *out) {
    if (!s || !pv || !out || n < 2) return -1;
    double sum = 0.0;
    for (size_t i = 0; i < 1000; i++) {
        size_t split = (n * (i % 80)) / 100;
        double r = strat_run(s, pv, split, n - split);
        sum += r;
    }
    *out = sum / 1000.0;
    return 0;
}
