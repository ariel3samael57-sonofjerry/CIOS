#include "indicators.h"

bool cios_bollinger_squeeze(double upper, double middle, double lower, double thresh) {
    if (middle <= 0.0) return false;
    double width = (upper - lower) / middle;
    return width < thresh;
}
