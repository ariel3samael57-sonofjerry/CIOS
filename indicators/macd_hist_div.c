#include <stdbool.h>

bool macd_hist_divergence(const double *hist, int len) {
    if (len < 4) return false;
    bool bull = hist[len-2] < 0 && hist[len-1] > hist[len-2] &&
                hist[len-3] > hist[len-2];
    bool bear = hist[len-2] > 0 && hist[len-1] < hist[len-2] &&
                hist[len-3] < hist[len-2];
    return bull || bear;
}
int macd_hist_divergence(const double *h, int n) {
  if (n < 4) return 0;
  if (h[n-2] > h[n-1] && h[n-3] < h[n-2]) return 1;
  if (h[n-2] < h[n-1] && h[n-3] > h[n-2]) return -1;
  return 0;
}
#include "cios.h"

int macd_hist_divergence(const double *h, int n) {
    if (n < 3) return 0;
    if (h[n-2] > 0 && h[n-1] < 0) return 1;
    if (h[n-2] < 0 && h[n-1] > 0) return -1;
    return 0;
}
