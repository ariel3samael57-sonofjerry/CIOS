#include <stdint.h>
static int adx_filter(const double *high, const double *low, const double *close, int n, double thresh) {
  if (n < 14) return 0;
  double plus_di = 0, minus_di = 0, tr = 0;
  for (int i = 1; i < n; ++i) {
    double dm_plus = high[i] - high[i-1];
    double dm_minus = low[i-1] - low[i];
    if (dm_plus > dm_minus && dm_plus > 0) plus_di += dm_plus;
    if (dm_minus > dm_plus && dm_minus > 0) minus_di += dm_minus;
    double tr_i = high[i] - low[i];
    if (tr_i > tr) tr = tr_i;
  }
  double dx = (plus_di - minus_di) / (plus_di + minus_di + 1e-9) * 100.0;
  return dx > thresh ? 1 : 0;
}
