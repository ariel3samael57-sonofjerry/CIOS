#include <stdbool.h>
bool ichimoku_exit(double close, double span_a, double span_b) {
    if (close < span_a && close < span_b) return true;
    return false;
}
