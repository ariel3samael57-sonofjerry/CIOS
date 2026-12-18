#include <stdbool.h>

double psar_step(double high, double low, double prev_sar, double *accel,
                 double max_accel, bool is_long, bool *flip) {
    double sar = prev_sar;
    if (is_long) {
        if (low < sar) { *flip = true; return high; }
        if (high > sar) sar = prev_sar + *accel * (high - prev_sar);
        if (*accel < max_accel) *accel += 0.02;
    } else {
        if (high > sar) { *flip = true; return low; }
        if (low < sar) sar = prev_sar + *accel * (prev_sar - low);
        if (*accel < max_accel) *accel += 0.02;
    }
    *flip = false;
    return sar;
}
