#include <stdint.h>
static int donchian_breakout(const int32_t *hi, const int32_t *lo, int n, int p) {
  if (n < p + 1) return 0;
  int32_t max = hi[n-p-1], min = lo[n-p-1];
  for (int i = n-p; i < n-1; ++i) { if (hi[i] > max) max = hi[i]; if (lo[i] < min) min = lo[i]; }
  if (hi[n-1] > max) return 1;
  if (lo[n-1] < min) return -1;
  return 0;
}
