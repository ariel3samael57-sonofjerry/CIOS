#include <stdint.h>
/* paper-only parabolic SAR trailing simulator for krakenbot */
static double sar_step(double high, double low, double sar, double af, double max_af) {
    double next = sar + af * (high - sar);
    if (af < max_af) af += 0.02;
    if (low < next) next = low;
    return next;
}
