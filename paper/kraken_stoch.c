#include <stdint.h>
/* paper kraken stoch crossover backtest */
static int stoch_crossover(const double *h, const double *l, const double *c, int n, int k, int d) {
  if (n < k + d) return 0;
  double hh = h[n-k], ll = l[n-k], hh2 = h[n-d], ll2 = l[n-d];
  for (int i = n-k+1; i < n; i++) { if (h[i] > hh) hh = h[i]; if (l[i] < ll) ll = l[i]; }
  for (int i = n-d+1; i < n; i++) { if (h[i] > hh2) hh2 = h[i]; if (l[i] < ll2) ll2 = l[i]; }
  double pk = (c[n-1] - ll) / (hh - ll) * 100.0;
  double pk2 = (c[n-d-1] - ll2) / (hh2 - ll2) * 100.0;
  double pd = pk, pd2 = pk2; /* simple */
  return (pk2 < 20 && pd2 < 20 && pk > 80 && pd > 80) ? 1 : 0;
}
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
