#include <stdbool.h>

bool bollinger_squeeze(double upper, double middle, double lower, double threshold) {
    if (threshold <= 0.0) return false;
    double width = upper - lower;
    return width > 0.0 && width < threshold;
}
