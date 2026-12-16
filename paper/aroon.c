#include <stdint.h>

double aroon(double *high, double *low, int n, int period) {
  if (n < period) return 0.0;
  int since_high = 0, since_low = 0;
  double max_h = high[n-period], min_l = low[n-period];
  for (int i = n-period+1; i < n; i++) {
    if (high[i] > max_h) { max_h = high[i]; since_high = n-i; }
    if (low[i] < min_l) { min_l = low[i]; since_low = n-i; }
  }
  double up = ((period - since_high) * 100.0) / period;
  double down = ((period - since_low) * 100.0) / period;
  return up - down;
}
