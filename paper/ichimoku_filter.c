#include <stdbool.h>

bool ichimoku_cloud_filter(const double *high, const double *low, const double *close, int len) {
    if (len < 52) return false;
    double tenkan = (high[len-9] + low[len-9]) / 2.0;
    double kijun = (high[len-26] + low[len-26]) / 2.0;
    double span_a = (tenkan + kijun) / 2.0;
    double span_b = (high[len-52] + low[len-52]) / 2.0;
    double close_val = close[len-1];
    return (close_val > span_a && close_val > span_b && span_a > span_b);
}
#include <stdbool.h>

bool ichimoku_cloud_filter(double tenkan, double kijun, double span_a, double span_b, double close) {
    if (tenkan > kijun && close > span_a && close > span_b) {
        return true;
    }
    return false;
}
