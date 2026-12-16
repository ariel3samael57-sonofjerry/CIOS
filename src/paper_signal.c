#include <stdint.h>

double paper_parabolic_sar(const double *high, const double *low, size_t len, double af_step, double af_max) {
    if (len < 2) return 0.0;
    double sar = low[0];
    double af = af_step;
    int is_long = 1;
    for (size_t i = 1; i < len; ++i) {
        if (is_long) {
            if (low[i] < sar) { is_long = 0; sar = high[i-1]; af = af_step; }
            else { sar += af * (high[i-1] - sar); if (af < af_max) af += af_step; }
        } else {
            if (high[i] > sar) { is_long = 1; sar = low[i-1]; af = af_step; }
            else { sar -= af * (sar - low[i-1]); if (af < af_max) af += af_step; }
        }
    }
    return sar;
}
