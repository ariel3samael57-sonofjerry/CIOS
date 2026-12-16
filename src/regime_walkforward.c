#include "cios.h"

int regime_walkforward_adx(double *prices, size_t n, double adx_thresh) {
    if (!prices || n < 14) return -1;
    double adx = 0.0;
    for (size_t i = 14; i < n; i++) {
        double tr = prices[i] - prices[i-1];
        if (tr < 0) tr = -tr;
        adx += tr;
    }
    adx /= (n - 14);
    return adx > adx_thresh ? 1 : 0;
}
