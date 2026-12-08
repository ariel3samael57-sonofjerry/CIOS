#include <stdint.h>
static int meanrev_backtest(const double *prices, int n, double thresh) {
  if (!prices || n < 2) return 0;
  double mean = 0.0;
  for (int i = 0; i < n; i++) mean += prices[i];
  mean /= n;
  int signals = 0;
  for (int i = 1; i < n; i++) {
    double dev = prices[i] - mean;
    if (dev > thresh) signals++;
    else if (dev < -thresh) signals--;
  }
  return signals;
}
