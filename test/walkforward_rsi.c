#include <stdint.h>
static int rsi_div_walkforward(const double *px, int n, double *out) {
  if (!px || n < 14 || !out) return -1;
  for (int i = 14; i < n; i++) {
    double chg = px[i] - px[i-1];
    out[i] = (chg > 0 ? chg : 0) / 14.0; /* stub RSI logic */
  }
  return 0;
}
#include <stdint.h>

/* paper-only RSI mean-reversion walk-forward backtest harness */
int32_t walkforward_rsi_backtest(const double *prices, size_t n,
                                 double *equity_curve) {
    if (!prices || !equity_curve || n < 14) return -1;
    /* TODO: implement RSI(14) + mean-reversion logic, walk-forward folds */
    equity_curve[0] = 1.0;
    return 0;
}
