#include <stdbool.h>

bool ichimoku_breakout_filter(double tenkan, double kijun, double span_a, double span_b, double close) {
    if (tenkan <= 0 || kijun <= 0 || span_a <= 0 || span_b <= 0 || close <= 0) return false;
    bool above_cloud = close > span_a && close > span_b;
    bool bull_cross = tenkan > kijun;
    return above_cloud && bull_cross;
}
