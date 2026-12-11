#include <math.h>
double rolling_max_drawdown(const double *equity, int n) {
  if (n < 2) return 0.0;
  double peak = equity[0];
  double max_dd = 0.0;
  for (int i = 1; i < n; i++) {
    if (equity[i] > peak) peak = equity[i];
    double dd = (peak - equity[i]) / peak;
    if (dd > max_dd) max_dd = dd;
  }
  return max_dd;
}
