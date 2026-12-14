#include <math.h>
static double sar_accel = 0.02;
static double sar_max = 0.2;
double paper_kraken_parabolic_sar(double high, double low, double *sar, double *ep, int *dir, double *af) {
    double next = *sar + *af * (*ep - *sar);
    if (*dir > 0) {
        if (low < next) { *dir = -1; next = *ep; *af = sar_accel; *ep = low; }
        else if (high > *ep) { *ep = high; if (*af < sar_max) *af += sar_accel; }
    } else {
        if (high > next) { *dir = 1; next = *ep; *af = sar_accel; *ep = high; }
        else if (low < *ep) { *ep = low; if (*af < sar_max) *af += sar_accel; }
    }
    *sar = next;
    return next;
}
