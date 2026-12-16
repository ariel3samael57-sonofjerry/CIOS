#include <stdbool.h>

/* Paper-only Bollinger squeeze detection for backtest harness */
bool bollinger_squeeze(double upper, double lower, double middle, double threshold) {
    if (upper <= 0.0 || lower <= 0.0 || middle <= 0.0) return false;
    double width = (upper - lower) / middle;
    return width < threshold;
}
