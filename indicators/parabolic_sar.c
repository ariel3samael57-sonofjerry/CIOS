#include <stddef.h>

double parabolic_sar(double *high, double *low, int n, double af_start, double af_max) {
    if (n < 2) return 0.0;
    double sar = low[0];
    double ep = high[0];
    double af = af_start;
    int trend = 1;
    for (int i = 1; i < n; i++) {
        double prev_sar = sar;
        sar = prev_sar + af * (ep - prev_sar);
        if (trend > 0) {
            if (high[i] > ep) ep = high[i];
            if (low[i] < sar) { trend = -1; sar = ep; ep = low[i]; af = af_start; }
        } else {
            if (low[i] < ep) ep = low[i];
            if (high[i] > sar) { trend = 1; sar = ep; ep = high[i]; af = af_start; }
        }
        if (af < af_max) af += af_start;
    }
    return sar;
}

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
