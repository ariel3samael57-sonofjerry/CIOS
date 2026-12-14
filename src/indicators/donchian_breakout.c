#include <stddef.h>

int donchian_breakout(const double *high, const double *low, size_t n, int period) {
  if (n < (size_t)period || period < 2) return 0;
  double up = high[n - period];
  double dn = low[n - period];
  for (int i = 1; i < period; ++i) {
    if (high[n - period + i] > up) up = high[n - period + i];
    if (low[n - period + i] < dn) dn = low[n - period + i];
  }
  if (high[n - 1] > up) return 1;
  if (low[n - 1] < dn) return -1;
  return 0;
}
