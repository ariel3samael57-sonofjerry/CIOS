#include <stdbool.h>

void parabolic_sar(const double *high, const double *low, double *sar, int n, double af_step, double af_max) {
    if (n < 2) return;
    double af = af_step;
    bool up = high[1] > high[0];
    double ep = up ? high[1] : low[1];
    sar[0] = up ? low[0] : high[0];
    for (int i = 1; i < n; i++) {
        sar[i] = sar[i-1] + af * (ep - sar[i-1]);
        if (up) {
            if (low[i] < sar[i]) { up = false; sar[i] = ep; af = af_step; ep = low[i]; }
            else if (high[i] > ep) { ep = high[i]; if (af < af_max) af += af_step; }
        } else {
            if (high[i] > sar[i]) { up = true; sar[i] = ep; af = af_step; ep = high[i]; }
            else if (low[i] < ep) { ep = low[i]; if (af < af_max) af += af_step; }
        }
    }
}
#include <stddef.h>

double parabolic_sar(const double *high, const double *low, size_t n, double af_step, double af_max) {
    if (!high || !low || n < 2) return 0.0;
    double sar = low[0];
    double af = af_step;
    double ep = high[0];
    for (size_t i = 1; i < n; ++i) {
        sar = sar + af * (ep - sar);
        if (high[i] > ep) ep = high[i];
        if (af < af_max) af += af_step;
    }
    return sar;
}
