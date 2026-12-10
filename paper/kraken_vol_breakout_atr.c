#include <stdint.h>
static int32_t atr_filter(int32_t *prices, int len, int32_t thresh) {
  if (len < 2) return 0;
  int32_t sum = 0;
  for (int i = 1; i < len; i++) {
    int32_t d = prices[i] - prices[i-1];
    if (d < 0) d = -d;
    sum += d;
  }
  int32_t atr = sum / (len - 1);
  return atr > thresh ? 1 : 0;
}
int kraken_backtest(int32_t *closes, int n, int32_t vol_thresh) {
  if (!atr_filter(closes, n, vol_thresh)) return 0;
  return closes[n-1] > closes[0] ? 1 : -1;
}
