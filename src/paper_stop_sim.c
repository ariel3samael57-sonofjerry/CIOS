#include <stdbool.h>

double parabolic_sar_trail(double high, double low, double prev_sar, double af, double *ep, bool *is_long) {
    double sar = prev_sar + af * (*ep - prev_sar);
    if (*is_long) {
        if (low < sar) { *is_long = false; *ep = low; af = 0.02; }
        else if (high > *ep) { *ep = high; if (af < 0.2) af += 0.02; }
    } else {
        if (high > sar) { *is_long = true; *ep = high; af = 0.02; }
        else if (low < *ep) { *ep = low; if (af < 0.2) af += 0.02; }
    }
    return sar;
}
