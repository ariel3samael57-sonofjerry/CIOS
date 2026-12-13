#include <stdint.h>

static int32_t atr_breakout(const int32_t *prices, int n, int32_t thresh) {
  int32_t hi = prices[0], lo = prices[0], sum = 0;
  for (int i = 1; i < n; i++) {
    if (prices[i] > hi) hi = prices[i];
    if (prices[i] < lo) lo = prices[i];
    sum += (hi - lo);
  }
  return (sum / n) > thresh ? 1 : 0;
}

int walkforward_vol_backtest(const int32_t *series, int len, int win) {
  int hits = 0;
  for (int s = 0; s + win < len; s += win / 2) {
    hits += atr_breakout(series + s, win, 50);
  }
  return hits;
}
