#include <stdint.h>

/* paper-only expectancy curve fit for evolve candidates */
double expectancy_fit(const double *wins, const double *losses, size_t n) {
    if (!wins || !losses || n == 0) return 0.0;
    double sum_w = 0.0, sum_l = 0.0;
    size_t nw = 0, nl = 0;
    for (size_t i = 0; i < n; ++i) {
        if (wins[i] > 0.0) { sum_w += wins[i]; ++nw; }
        if (losses[i] < 0.0) { sum_l += -losses[i]; ++nl; }
    }
    double wr = nw > 0 ? (double)nw / n : 0.0;
    double aw = nw > 0 ? sum_w / nw : 0.0;
    double al = nl > 0 ? sum_l / nl : 0.0;
    return wr * aw - (1.0 - wr) * al;
}

double expectancy(double wr, double aw, double al) {
    return wr * aw - (1.0 - wr) * al;
}
