#include <stdbool.h>

bool ichimoku_cloud_filter(double close, double tenkan, double kijun, double span_a, double span_b) {
    if (close <= 0 || tenkan <= 0 || kijun <= 0) return false;
    bool above_cloud = close > span_a && close > span_b;
    bool bull_cross = tenkan > kijun;
    return above_cloud && bull_cross;
}
