/* paper only, synthetic series */
#include <stddef.h>
double mr_backtest(const double *p, size_t n) {
  if (!p || n < 2) return 0.0;
  double s = 0.0;
  for (size_t i = 0; i < n; i++) s += p[i];
  double m = s / n;
  double rev = 0.0;
  for (size_t i = 1; i < n; i++) {
    if (p[i] < m) rev += (m - p[i]);
  }
  return rev / n;
}
