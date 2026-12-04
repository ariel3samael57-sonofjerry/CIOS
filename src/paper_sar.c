#include <stdint.h>

static double sar_step(double af, double ep, double sar, double high, double low, int is_long) {
    double next = sar + af * (ep - sar);
    if (is_long) {
        if (low < next) next = low;
        if (high > ep) ep = high;
    } else {
        if (high > next) next = high;
        if (low < ep) ep = low;
    }
    return next;
}
