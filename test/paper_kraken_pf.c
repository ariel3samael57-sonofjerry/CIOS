#include <stdint.h>

/* paper-only: profit factor per walk-forward fold */
static double pf_fold(const double* pnl, int n) {
    double gp = 0.0, gl = 0.0;
    for (int i = 0; i < n; i++) {
        if (pnl[i] > 0) gp += pnl[i];
        else gl -= pnl[i];
    }
    return (gl > 0.0) ? (gp / gl) : 0.0;
}
