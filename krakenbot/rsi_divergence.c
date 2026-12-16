#include <stdint.h>
static inline int rsi_divergence(const double *price, const double *rsi, int n) {
  if (n < 3) return 0;
  int bull = (price[n-1] < price[n-2]) && (rsi[n-1] > rsi[n-2]) && (rsi[n-2] > rsi[n-3]);
  int bear = (price[n-1] > price[n-2]) && (rsi[n-1] < rsi[n-2]) && (rsi[n-2] < rsi[n-3]);
  if (bull) return 1;
  if (bear) return -1;
  return 0;
}
