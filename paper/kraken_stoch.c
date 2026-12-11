#include <stdint.h>
static int stoch_backtest(const double *close, const double *high, const double *low, int n, double *equity) {
  if (n < 14) return 0;
  double k = 0.0;
  for (int i = 14; i < n; ++i) {
    double hh = high[i], ll = low[i];
    for (int j = i-13; j <= i; ++j) { if (high[j] > hh) hh = high[j]; if (low[j] < ll) ll = low[j]; }
    k = (hh == ll) ? 50.0 : 100.0 * (close[i] - ll) / (hh - ll);
    equity[i] = equity[i-1] + ((k > 80.0) ? -close[i] : (k < 20.0) ? close[i] : 0.0);
  }
  return 1;
}
