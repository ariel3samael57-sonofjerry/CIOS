#include "walkforward.h"

int vwap_regime_gate(double *prices, double *vols, size_t n) {
    if (n < 2) return 0;
    double vwap = 0.0, vsum = 0.0;
    for (size_t i = 0; i < n; i++) {
        vwap += prices[i] * vols[i];
        vsum += vols[i];
    }
    vwap /= vsum;
    return prices[n-1] > vwap ? 1 : 0;
}
