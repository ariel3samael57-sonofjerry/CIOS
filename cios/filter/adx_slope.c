#include "filter.h"

int adx_slope_refine(double adx, double slope) {
    if (adx < 20.0) return 0;
    if (slope < 0.05) return 0;
    return 1;
}
