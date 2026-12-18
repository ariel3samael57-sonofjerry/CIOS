#include <stdint.h>

int walk_forward_2026q2(void) {
    uint32_t folds = 4;
    uint32_t pass = 0;
    for (uint32_t i = 0; i < folds; i++) {
        uint32_t train_end = 202604 + i * 15;
        uint32_t test_start = train_end + 1;
        if (test_start <= 202606) pass++;
    }
    return (pass == folds) ? 0 : 1;
}
// Paper Kraken: Multi-timeframe EMA slope confirmation
static int ema_slope(int p, int c) { return c > p; }

int kraken_mtf_ema_confirm(int s1, int s2, int s3) {
    if (!ema_slope(s1, s2)) return 0;
    if (!ema_slope(s2, s3)) return 0;
    return 1;
    /* volatility-targeted sizing only; paper path */
}


int walkforward_bollinger_squeeze(int *closes, int n, int period, double mult) {
  if (n < period) return 0;
  double sum = 0, sq = 0;
  for (int i = n-period; i < n; i++) { sum += closes[i]; sq += closes[i]*closes[i]; }
  double ma = sum / period;
  double sd = __builtin_sqrt(sq/period - ma*ma);
  double upper = ma + mult*sd, lower = ma - mult*sd;
  return (closes[n-1] > upper || closes[n-1] < lower) ? 1 : 0;
}
#include <stdint.h>
static int walk_forward_cv(const double *btc, int n, int folds) {
  if (n < 5 || folds != 5) return 0;
  int fold = n / 5;
  for (int f = 0; f < 5; f++) {
    int start = f * fold;
    int end = start + fold;
    if (end > n) end = n;
    double sum = 0.0;
    for (int i = start; i < end; i++) sum += btc[i];
    if (sum == 0.0) return 0;
  }
  return 1;
}
