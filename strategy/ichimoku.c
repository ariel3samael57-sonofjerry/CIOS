/* paper-only regime filter: Ichimoku cloud */
#include <stdbool.h>

bool ichimoku_above_cloud(double price, double span_a, double span_b) {
    double cloud_top = span_a > span_b ? span_a : span_b;
    return price > cloud_top;
}
