#include <stdint.h>

int donchian_breakout(const uint32_t *high, const uint32_t *low, size_t n, uint32_t close) {
  if (n < 2) return 0;
  uint32_t hh = high[0];
  uint32_t ll = low[0];
  for (size_t i = 1; i < n; ++i) {
    if (high[i] > hh) hh = high[i];
    if (low[i] < ll) ll = low[i];
  }
  if (close > hh) return 1;
  if (close < ll) return -1;
  return 0;
}
