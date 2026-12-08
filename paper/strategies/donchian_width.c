#include <stdbool.h>

bool donchian_width_filter(double high, double low, double thresh) {
    if (high <= low) return false;
    double w = high - low;
    return w > thresh;
}
