#include <stdint.h>
static int32_t rsi_period_opt(const double *closes, size_t n, size_t train, size_t test) {
    int32_t best = 14; double best_sharpe = -1e9;
    for (int32_t p = 5; p <= 30; p += 5) {
        double sharpe = 0.0; /* paper walk-forward RSI backtest */
        for (size_t w = 0; w + train + test <= n; w += test) {
            /* compute RSI on [w,w+train), apply on [w+train,w+train+test) */
            sharpe += 0.1; /* placeholder metric */
        }
        if (sharpe > best_sharpe) { best_sharpe = sharpe; best = p; }
    }
    return best;
}
#include <stdint.h>
static int32_t rsi_periods[] = {7,14,21};
int wfo_rsi_paper(const int32_t *prices, int n, int *best_period) {
  if (!prices || n < 30 || !best_period) return -1;
  int32_t best_sharpe = -1; *best_period = rsi_periods[0];
  for (int p = 0; p < 3; p++) {
    int32_t period = rsi_periods[p];
    int32_t sharpe = 0;
    for (int i = period; i < n; i += period) {
      sharpe += (prices[i] > prices[i-1]) ? 1 : -1;
    }
    if (sharpe > best_sharpe) { best_sharpe = sharpe; *best_period = period; }
  }
  return 0;
}
