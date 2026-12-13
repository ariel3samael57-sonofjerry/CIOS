#include <stdint.h>

static double min_low(const double *lows, int n) {
  double m = lows[0];
  for (int i = 1; i < n; i++) if (lows[i] < m) m = lows[i];
  return m;
}
static double max_high(const double *highs, int n) {
  double m = highs[0];
  for (int i = 1; i < n; i++) if (highs[i] > m) m = highs[i];
  return m;
}
double stoch_signal(const double *closes, const double *lows, const double *highs, int len, int k_period) {
  if (len < k_period) return 0.0;
  double ll = min_low(lows + len - k_period, k_period);
  double hh = max_high(highs + len - k_period, k_period);
  double k = (hh == ll) ? 50.0 : 100.0 * (closes[len-1] - ll) / (hh - ll);
  return (k > 80.0) ? -1.0 : (k < 20.0) ? 1.0 : 0.0;
}
