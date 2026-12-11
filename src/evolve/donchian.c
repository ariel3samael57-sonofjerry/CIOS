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
