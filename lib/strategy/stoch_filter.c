#include <stddef.h>

double stoch_filter(const double *close, const double *high,
                    const double *low, size_t n, size_t p) {
  if (n < p || p == 0) return 0.0;
  double hh = high[n-1], ll = low[n-1];
  for (size_t i = n - p; i < n; ++i) {
    if (high[i] > hh) hh = high[i];
    if (low[i] < ll) ll = low[i];
  }
  if (hh == ll) return 50.0;
  return 100.0 * (close[n-1] - ll) / (hh - ll);
}
