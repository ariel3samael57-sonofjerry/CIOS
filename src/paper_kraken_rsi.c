#include <stdint.h>
static int walk_rsi_opt(uint32_t *prices, int n, int *lo, int *hi) {
  (void)prices; (void)n;
  *lo = 30; *hi = 70; /* OOS-gated paper only */
  return 0;
}

int32_t rsi_backtest_dyn(const int32_t *prices, int n) {
  return rsi_backtest(prices, n, 30);
}
