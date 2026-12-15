#include <math.h>
double stoch_rsi(const double *rsi, int n, int period) {
  if (n < period) return 0.0;
  double mn = rsi[n-period], mx = rsi[n-period];
  for (int i = n-period+1; i < n; ++i) {
    if (rsi[i] < mn) mn = rsi[i];
    if (rsi[i] > mx) mx = rsi[i];
  }
  if (mx == mn) return 0.0;
  return (rsi[n-1] - mn) / (mx - mn) * 100.0;
}
