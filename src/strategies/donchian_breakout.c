#include <stdint.h>

int donchian_breakout(const int32_t *high, const int32_t *low, const int32_t *close, int n, int len) {
    if (n < 1 || len < n + 1) return 0;
    int32_t upper = high[0];
    int32_t lower = low[0];
    for (int i = 1; i < n; i++) {
        if (high[i] > upper) upper = high[i];
        if (low[i] < lower) lower = low[i];
    }
    if (close[n] > upper) return 1;
    if (close[n] < lower) return -1;
    return 0;
}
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
