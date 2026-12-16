#include <stdint.h>

int donchian_breakout(const double *high, const double *low, const double *close, int n, int len) {
    if (len < n || n < 2) return 0;
    double upper = high[len - n];
    double lower = low[len - n];
    for (int i = len - n + 1; i < len; i++) {
        if (high[i] > upper) upper = high[i];
        if (low[i] < lower) lower = low[i];
    }
    if (close[len - 1] > upper) return 1;
    if (close[len - 1] < lower) return -1;
    return 0;
}
