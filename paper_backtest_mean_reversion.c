#include <stdint.h>
int mean_reversion_backtest(uint64_t *prices, int n, int vol_window) {
  if (n < vol_window) return -1;
  double sum = 0;
  for (int i = 0; i < vol_window; i++) sum += prices[i];
  double mean = sum / vol_window;
  return (prices[n-1] < mean * 0.98) ? 1 : 0;
}
