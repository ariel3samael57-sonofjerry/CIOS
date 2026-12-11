#include <stdint.h>
double stoch_osc(const double *high, const double *low, const double *close, int n, int k) {
  if (n < 1 || k < 1) return 0.0;
  double hh = high[0], ll = low[0];
  for (int i = 1; i < n && i < k; ++i) {
    if (high[i] > hh) hh = high[i];
    if (low[i] < ll) ll = low[i];
  }
  double den = hh - ll;
  return den > 0.0 ? 100.0 * (close[0] - ll) / den : 50.0;
}
#include <stdint.h>

static inline uint32_t stoch(uint32_t close, uint32_t low, uint32_t high, uint32_t period) {
    if (high == low || period == 0) return 0;
    uint32_t k = 100 * (close - low) / (high - low);
    if (k > 100) k = 100;
    return k;
}
