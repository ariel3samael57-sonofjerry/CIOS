#include <stdbool.h>

double parabolic_sar(double high, double low, double prev_sar, double accel, double max_accel, bool is_long) {
    double sar = prev_sar;
    if (is_long) {
        if (low < sar) {
            sar = high;
            accel = 0.02;
        } else if (high > sar) {
            sar = sar + accel * (high - sar);
            if (accel < max_accel) accel += 0.02;
        }
    } else {
        if (high > sar) {
            sar = low;
            accel = 0.02;
        } else if (low < sar) {
            sar = sar + accel * (low - sar);
            if (accel < max_accel) accel += 0.02;
        }
    }
    return sar;
}
