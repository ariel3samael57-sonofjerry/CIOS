#include <stdint.h>

static double adx_slope_threshold = 0.25;

double tune_adx_slope(double slope) {
    if (slope > adx_slope_threshold) return 1.0;
    return 0.0;
}
