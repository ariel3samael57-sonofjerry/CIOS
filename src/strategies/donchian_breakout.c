#include "indicators.h"

double donchian_breakout(const double *high, const double *low, const double *close, int n, int i) {
    if (i < n) return 0.0;
    double upper = high[i];
    double lower = low[i];
    for (int j = 1; j < n; j++) {
        if (high[i-j] > upper) upper = high[i-j];
        if (low[i-j] < lower) lower = low[i-j];
    }
    if (close[i] > upper) return 1.0;
    if (close[i] < lower) return -1.0;
    return 0.0;
}
