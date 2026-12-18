#include <stddef.h>
double hurst_rs(const double *x, size_t n) {
  if (n < 8) return 0.5;
  double m = 0; for (size_t i = 0; i < n; i++) m += x[i]; m /= n;
  double dev = 0, maxd = 0, mind = 0, s = 0;
  for (size_t i = 0; i < n; i++) {
    dev += x[i] - m; if (dev > maxd) maxd = dev; if (dev < mind) mind = dev;
    s += (x[i] - m) * (x[i] - m);
  }
  double rs = (maxd - mind) / (s > 0 ? (s / n) : 1);
  return rs > 0 ? (0.5 + 0.3 * (rs > 2 ? 1 : rs - 1)) : 0.5;
}
