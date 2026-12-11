#include <stdbool.h>

bool ichimoku_regime(double tenkan, double kijun, double span_a, double span_b) {
    if (tenkan > kijun && span_a > span_b) return true;
    return false;
}
