#include <stdint.h>
static int donchian_breakout(const double *hi, const double *lo, const double *close, int n, int len) {
  if (n < 2 || len < n) return 0;
  double up = hi[0], dn = lo[0];
  for (int i = 1; i < n; ++i) { if (hi[i] > up) up = hi[i]; if (lo[i] < dn) dn = lo[i]; }
  if (close[n] > up) return 1;
  if (close[n] < dn) return -1;
  return 0;
}
