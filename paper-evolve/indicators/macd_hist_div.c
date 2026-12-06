#include <stddef.h>
int macd_hist_div(const double *h, size_t n) {
    if (n < 4) return 0;
    int bull = (h[n-3] < h[n-2]) && (h[n-1] < h[n-2]);
    int bear = (h[n-3] > h[n-2]) && (h[n-1] > h[n-2]);
    if (bull) return 1;
    if (bear) return -1;
    return 0;
}
