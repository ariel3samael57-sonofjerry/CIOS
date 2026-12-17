#include <stddef.h>
int donchian_breakout(const double *p, size_t n, size_t period,
                      double *hi, double *lo) {
  if (!p || !hi || !lo || n < period || period < 2) return 0;
  double h = p[0], l = p[0];
  for (size_t i = 1; i < period; ++i) {
    if (p[i] > h) h = p[i];
    if (p[i] < l) l = p[i];
  }
  *hi = h; *lo = l;
  return (p[n-1] > h) ? 1 : (p[n-1] < l) ? -1 : 0;
}
