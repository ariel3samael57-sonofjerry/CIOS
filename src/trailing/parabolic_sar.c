#include <stdbool.h>

double parabolic_sar(double high, double low, double *sar, double *ep, double *af, double accel, double max_af, bool long_pos) {
    double prev_sar = *sar;
    if (long_pos) {
        *sar = prev_sar + *af * (*ep - prev_sar);
        if (low < *sar) { *sar = prev_sar; long_pos = false; *af = accel; *ep = low; }
        else if (high > *ep) { *ep = high; if (*af < max_af) *af += accel; }
    } else {
        *sar = prev_sar + *af * (*ep - prev_sar);
        if (high > *sar) { *sar = prev_sar; long_pos = true; *af = accel; *ep = high; }
        else if (low < *ep) { *ep = low; if (*af < max_af) *af += accel; }
    }
    return *sar;
}
