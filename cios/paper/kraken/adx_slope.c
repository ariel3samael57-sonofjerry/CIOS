#include "kernel.h"

/* ADX slope filter refinement */
static inline int adx_slope_ok(double adx, double prev) {
    double slope = adx - prev;
    return slope > 0.0 && adx > 25.0;
}
