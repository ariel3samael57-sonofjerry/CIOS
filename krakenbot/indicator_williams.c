#include <stdint.h>
static inline double williams_r(const double *high, const double *low, const double *close, int len, int period) {
  if (len < period) return 0.0;
  double hh = high[len-1], ll = low[len-1];
  for (int i = 1; i < period; i++) {
    if (high[len-i] > hh) hh = high[len-i];
    if (low[len-i] < ll) ll = low[len-i];
  }
  double r = (hh - close[len-1]) / (hh - ll) * -100.0;
  return r;
}
