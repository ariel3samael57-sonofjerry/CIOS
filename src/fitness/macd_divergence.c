#include <stdint.h>

/* paper-only MACD hist divergence for evolve fitness */
int32_t macd_hist_divergence(const int32_t *hist, size_t n) {
    if (n < 4) return 0;
    int32_t bull = (hist[n-1] > hist[n-2]) && (hist[n-3] < hist[n-2]);
    int32_t bear = (hist[n-1] < hist[n-2]) && (hist[n-3] > hist[n-2]);
    if (bull) return 1;
    if (bear) return -1;
    return 0;
}
