#include <stdbool.h>

bool regime_adx_slope(double slope, double thresh) {
    if (slope > thresh) return true;
    return false;
}
