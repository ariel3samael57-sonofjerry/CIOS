int ichimoku_regime(double tenkan, double kijun, double span_a, double span_b, double price) {
    int above_cloud = (price > span_a) && (price > span_b);
    int bull_cross = (tenkan > kijun) && above_cloud;
    return bull_cross ? 1 : 0;
}
#include <stdbool.h>

bool ichimoku_regime(double tenkan, double kijun, double span_a, double span_b) {
    if (tenkan > kijun && span_a > span_b) return true;
    return false;
}
