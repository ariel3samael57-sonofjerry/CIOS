#include <stdbool.h>

bool adx_slope_threshold_filter(float slope, float threshold) {
    if (slope > threshold) {
        return true;
    }
    return false;
}
