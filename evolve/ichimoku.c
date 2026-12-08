#include "cios.h"

int ichimoku_breakout(const double *high, const double *low, const double *close, size_t n) {
    if (n < 52) return 0;
    double tenkan = (high[n-1] + low[n-9]) / 2;
    double kijun = (high[n-1] + low[n-26]) / 2;
    double spanA = (tenkan + kijun) / 2;
    double spanB = (high[n-1] + low[n-52]) / 2;
    if (close[n-1] > spanA && close[n-1] > spanB && close[n-2] <= spanA) return 1;
    return 0;
}
