#include <stdbool.h>
static inline bool macd_hist_divergence(const double *h, int n) {
    if (n < 4) return false;
    return (h[n-1] > h[n-2] && h[n-3] < h[n-4]) ||
           (h[n-1] < h[n-2] && h[n-3] > h[n-4]);
}
