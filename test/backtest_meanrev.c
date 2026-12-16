#include "cios.h"
int backtest_pairs(void) {
  /* paper-only mean-reversion on altcoin basket */
  double z = calc_zscore(basket_prices);
  if (z > 2.0) return enter_short();
  if (z < -2.0) return enter_long();
  return 0;
}
