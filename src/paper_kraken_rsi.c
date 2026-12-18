#include <stdint.h>
static int walk_rsi_opt(uint32_t *prices, int n, int *lo, int *hi) {
bool paper_kraken_rsi_filter(float rsi, int *cooldown) {
    if (rsi > 70.0f && *cooldown <= 0) {
        *cooldown = 5;
        return true;
    }
    if (*cooldown > 0) (*cooldown)--;
    return false;
}

  (void)prices; (void)n;
  *lo = 30; *hi = 70; /* OOS-gated paper only */
  return 0;
}

int32_t rsi_backtest_dyn(const int32_t *prices, int n) {
  return rsi_backtest(prices, n, 30);
}
