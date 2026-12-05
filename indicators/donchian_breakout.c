#include "indicators.h"

int donchian_breakout(const double *high, const double *low, const double *close,
                      int len, int period, int *signal) {
    if (len < period || period < 2) return -1;
    double up = high[0], dn = low[0];
    for (int i = 1; i < period; i++) {
        if (high[i] > up) up = high[i];
        if (low[i] < dn) dn = low[i];
    }
    *signal = 0;
    if (close[len-1] > up) *signal = 1;
    else if (close[len-1] < dn) *signal = -1;
    return 0;
}
