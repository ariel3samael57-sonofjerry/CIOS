#include <stdbool.h>
static double sar_step(double high, double low, double sar, double af, double max_af, bool is_long, double *ep) {
    double next = sar + af * (*ep - sar);
    if (is_long) {
        if (low < next) { is_long = false; next = *ep; af = 0.02; *ep = low; }
        else if (high > *ep) { *ep = high; if (af < max_af) af += 0.02; }
    } else {
        if (high > next) { is_long = true; next = *ep; af = 0.02; *ep = high; }
        else if (low < *ep) { *ep = low; if (af < max_af) af += 0.02; }
    }
    return next;
}
