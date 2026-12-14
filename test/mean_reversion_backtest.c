/* paper only, synthetic series */
static int32_t mean_rev_backtest(const int32_t *spreads, int n) {
    int32_t sum = 0, mean, dev = 0;
    for (int i = 0; i < n; i++) sum += spreads[i];
    mean = sum / n;
    for (int i = 0; i < n; i++) {
        int32_t d = spreads[i] - mean;
        dev += (d < 0 ? -d : d);
    }
    return dev / n;
}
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
