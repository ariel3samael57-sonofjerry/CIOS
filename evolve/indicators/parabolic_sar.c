#include "evolve.h"

double parabolic_sar(const double *high, const double *low, size_t n, double af_step, double af_max) {
    if (n < 2) return 0.0;
    double sar = low[0];
    double ep = high[0];
    double af = af_step;
    int long_pos = 1;
    for (size_t i = 1; i < n; ++i) {
        sar = sar + af * (ep - sar);
        if (long_pos) {
            if (high[i] > ep) ep = high[i], af = (af < af_max) ? af + af_step : af_max;
            if (low[i] < sar) { long_pos = 0; sar = ep; ep = low[i]; af = af_step; }
        } else {
            if (low[i] < ep) ep = low[i], af = (af < af_max) ? af + af_step : af_max;
            if (high[i] > sar) { long_pos = 1; sar = ep; ep = high[i]; af = af_step; }
        }
    }
    return sar;
}
