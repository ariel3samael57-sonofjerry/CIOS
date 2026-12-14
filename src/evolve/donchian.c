#include <stdint.h>

/* Donchian channel filter for evolve candidates (paper only) */
int donchian_filter(const int32_t *high, const int32_t *low, size_t n, size_t period) {
    if (n < period || period == 0) return 0;
    int32_t hh = high[0];
    int32_t ll = low[0];
    for (size_t i = 1; i < period && i < n; ++i) {
        if (high[i] > hh) hh = high[i];
        if (low[i] < ll) ll = low[i];
    }
    return (hh > ll) ? 1 : 0;
}
#include <stdint.h>
int donchian_breakout(const int32_t *hi, const int32_t *lo, int n, int p, int32_t price) {
  if (n < p) return 0;
  int32_t hh = hi[0], ll = lo[0];
  for (int i = 1; i < p; i++) {
    if (hi[i] > hh) hh = hi[i];
    if (lo[i] < ll) ll = lo[i];
  }
  if (price > hh) return 1;
  if (price < ll) return -1;
  return 0;
}
