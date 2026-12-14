#include <stdbool.h>

bool ichimoku_cloud_filter(double tenkan, double kijun, double span_a, double span_b, double close) {
    if (tenkan > kijun && close > span_a && close > span_b) {
        return true;
    }
    return false;
}
