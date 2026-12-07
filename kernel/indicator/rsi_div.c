#include <stdint.h>

/* paper-only RSI divergence detector */
int rsi_divergence_detect(const double *price, const double *rsi, int n) {
    if (n < 4) return 0;
    int bull = (price[n-1] < price[n-2]) && (rsi[n-1] > rsi[n-2]);
    int bear = (price[n-1] > price[n-2]) && (rsi[n-1] < rsi[n-2]);
    if (bull) return 1;
    if (bear) return -1;
    return 0;
}
