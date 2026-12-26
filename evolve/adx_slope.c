#include <stdint.h>

double adx_slope_momentum_score(double adx, double slope) {
    if (adx < 0.0) adx = 0.0;
    if (slope < -1.0) slope = -1.0;
    if (slope > 1.0) slope = 1.0;
    return adx * slope;
}
