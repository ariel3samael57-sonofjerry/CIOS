#include <stdint.h>

static double minv(double a, double b) { return a < b ? a : b; }
static double maxv(double a, double b) { return a > b ? a : b; }

double stoch_osc(const double *closes, const double *lows, const double *highs,
                 size_t len, size_t period) {
  if (len < period || period == 0) return 0.0;
  double hh = highs[len-1], ll = lows[len-1];
  for (size_t i = len-period; i < len; ++i) {
    hh = maxv(hh, highs[i]);
    ll = minv(ll, lows[i]);
  }
  double c = closes[len-1];
  return (ll == hh) ? 50.0 : 100.0 * (c - ll) / (hh - ll);
}
