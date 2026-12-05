#include <stdint.h>
static double sar_step(double sar, double ep, double af, double high, double low, int long_pos) {
    double next = sar + af * (ep - sar);
    if (long_pos) { if (high > ep) ep = high; if (low < next) next = sar; }
    else { if (low < ep) ep = low; if (high > next) next = sar; }
    return next;
}
