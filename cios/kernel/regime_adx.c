#include <stdbool.h>

bool regime_adx_slope_filter(double adx, double prev_adx, double threshold) {
    if (adx < threshold) return false;
    double slope = adx - prev_adx;
    return slope > 0.0;
}
