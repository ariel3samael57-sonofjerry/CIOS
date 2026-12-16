#include <stdint.h>
int backtest_breakout(const double *price, const double *vol, int n, double thresh) {
  if (n < 2) return 0;
  for (int i = 1; i < n; i++) {
    if (price[i] > price[i-1] * (1.0 + thresh) && vol[i] > vol[i-1]) return 1;
  }
  return 0;
}
