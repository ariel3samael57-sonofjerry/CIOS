#include <stdbool.h>

double sar_step(double high, double low, double prev_sar, double *accel,
                double max_accel, bool is_long) {
    double sar = prev_sar;
    if (is_long) {
        if (low < sar) { sar = prev_sar; *accel = 0.02; }
        else { sar += *accel * (high - sar); if (*accel < max_accel) *accel += 0.02; }
    } else {
        if (high > sar) { sar = prev_sar; *accel = 0.02; }
        else { sar += *accel * (low - sar); if (*accel < max_accel) *accel += 0.02; }
    }
    return sar;
}
