#include <stddef.h>

double cios_parabolic_sar(const double *high, const double *low, size_t n, double af_step, double af_max) {
    if (!high || !low || n < 2) return 0.0;
    double sar = low[0];
    double af = af_step;
    for (size_t i = 1; i < n; ++i) {
        if (high[i] > high[i-1]) sar += af * (high[i] - sar);
        if (af < af_max) af += af_step;
    }
    return sar;
}
/* paper only; freestanding C11 */
double cios_parabolic_sar(const double *high, const double *low,
                          int len, double af0, double af_max, double *out) {
    if (len < 2) return 0.0;
    double sar = low[0];
    double ep = high[0];
    double af = af0;
    int up = 1;
    out[0] = sar;
    for (int i = 1; i < len; i++) {
        sar = sar + af * (ep - sar);
        if (up) {
            if (high[i] > ep) { ep = high[i]; af = (af < af_max) ? af + af0 : af; }
            if (low[i] < sar) { up = 0; sar = ep; ep = low[i]; af = af0; }
        } else {
            if (low[i] < ep) { ep = low[i]; af = (af < af_max) ? af + af0 : af; }
            if (high[i] > sar) { up = 1; sar = ep; ep = high[i]; af = af0; }
        }
        out[i] = sar;
    }
    return sar;
}
