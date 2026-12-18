#include <stdint.h>

static double sharpe_weight(double ret, double vol) {
    return (vol > 0.0) ? (ret / vol) : 0.0;
}

double ensemble_vote(const double *rets, const double *vols, int n) {
    double wsum = 0.0, rsum = 0.0;
    for (int i = 0; i < n; i++) {
        double w = sharpe_weight(rets[i], vols[i]);
        rsum += w * rets[i];
        wsum += w;
    }
    return (wsum > 0.0) ? (rsum / wsum) : 0.0;
}
