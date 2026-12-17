#include "evolve.h"

static double profit_factor(const double *pnl, size_t n) {
    double gp = 0.0, gl = 0.0;
    for (size_t i = 0; i < n; i++) {
        if (pnl[i] > 0) gp += pnl[i]; else gl -= pnl[i];
    }
    return gl > 0.0 ? gp / gl : 0.0;
}

void evolve_pf(double *weights, const double *pnl, size_t n) { weights[0] = profit_factor(pnl, n); }
