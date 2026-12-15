#include <math.h>

double paper_stop_parabolic_sar(double high, double low, double close,
                                double *sar, double *ep, double *af,
                                double accel, double max_accel) {
    if (*sar > close) {
        if (low < *sar) *sar = low;
        if (high > *ep) { *ep = high; *af = (*af < max_accel) ? *af + accel : max_accel; }
    } else {
        if (high > *sar) *sar = high;
        if (low < *ep) { *ep = low; *af = (*af < max_accel) ? *af + accel : max_accel; }
    }
    return *sar;
}
