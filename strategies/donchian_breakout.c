#include "signal.h"

int donchian_breakout(const double *high, const double *low, const double *close, int n, int len) {
    if (len < n) return 0;
    double up = high[0];
    double dn = low[0];
    for (int i = 1; i < n; i++) {
        if (high[i] > up) up = high[i];
        if (low[i] < dn) dn = low[i];
    }
    if (close[len-1] > up) return 1;
    if (close[len-1] < dn) return -1;
    return 0;
}
