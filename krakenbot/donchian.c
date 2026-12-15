#include <stddef.h>
void donchian(const double *h, const double *l, size_t n, size_t m,
              double *u, double *d, double *mid) {
  for (size_t i = n - 1; i < m; ++i) {
    double mx = h[i], mn = l[i];
    for (size_t j = 1; j < n; ++j) {
      if (h[i - j] > mx) mx = h[i - j];
      if (l[i - j] < mn) mn = l[i - j];
    }
    u[i] = mx; d[i] = mn; mid[i] = (mx + mn) * 0.5;
  }
}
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
