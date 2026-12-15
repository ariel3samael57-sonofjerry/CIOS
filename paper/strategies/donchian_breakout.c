int donchian_breakout_signal(int price, int upper, int lower) {
    if (price > upper) return 1;
    if (price < lower) return -1;
    return 0;
}
#include "strategy.h"

int donchian_breakout(const double *high, const double *low, const double *close, int n, int len) {
    if (n < len) return 0;
    double up = high[n-len];
    double dn = low[n-len];
    for (int i = n-len+1; i < n; i++) {
        if (high[i] > up) up = high[i];
        if (low[i] < dn) dn = low[i];
    }
    if (close[n-1] > up) return 1;
    if (close[n-1] < dn) return -1;
    return 0;
}
