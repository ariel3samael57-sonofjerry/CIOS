#include <stdint.h>

int32_t kraken_backtest_mean_reversion(const int32_t *prices, uint32_t n, int32_t mean, int32_t thresh) {
  int32_t pnl = 0;
  for (uint32_t i = 0; i < n; i++) {
    int32_t dev = prices[i] - mean;
    if (dev > thresh) pnl -= dev;
    else if (dev < -thresh) pnl += -dev;
  }
  return pnl;
}
