#include <stddef.h>
int macd_hist_xover(const double *h, size_t n) {
    if (n < 2) return 0;
    if (h[n-2] < 0.0 && h[n-1] > 0.0) return 1;
    if (h[n-2] > 0.0 && h[n-1] < 0.0) return -1;
    return 0;
}
