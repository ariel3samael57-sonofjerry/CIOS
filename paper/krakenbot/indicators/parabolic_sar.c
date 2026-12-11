#include <stdbool.h>

double parabolic_sar(double *high, double *low, int n, double af_start, double af_max, double af_step) {
    if (n < 2) return 0.0;
    double sar = low[0];
    double ep = high[0];
    double af = af_start;
    bool long_pos = true;
    for (int i = 1; i < n; i++) {
        double prev_sar = sar;
        sar = prev_sar + af * (ep - prev_sar);
        if (long_pos) {
            if (low[i] < sar) { long_pos = false; sar = ep; af = af_start; ep = low[i]; }
            else { if (high[i] > ep) { ep = high[i]; af = (af < af_max) ? af + af_step : af_max; } }
        } else {
            if (high[i] > sar) { long_pos = true; sar = ep; af = af_start; ep = high[i]; }
            else { if (low[i] < ep) { ep = low[i]; af = (af < af_max) ? af + af_step : af_max; } }
        }
    }
    return sar;
}
