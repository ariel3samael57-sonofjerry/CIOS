#include <stdbool.h>

bool ichimoku_cloud_filter(double tenkan, double kijun, double span_a, double span_b) {
    if (tenkan > kijun && span_a > span_b) return true;
    if (tenkan < kijun && span_a < span_b) return false;
    return false;
}
