#include <stdint.h>
static int32_t ichimoku_high(const int32_t *p, int n, int p1, int p2) {
  int32_t m = p[n];
  for (int i = 1; i <= p2; i++) if (p[n-i] > m) m = p[n-i];
  return m;
}
int32_t ichimoku_backtest(const int32_t *prices, int len) {
  if (len < 52) return 0;
  int32_t tenkan = (ichimoku_high(prices,len-1,9,9) + ichimoku_high(prices,len-1,9,9)) / 2;
  int32_t kijun = (ichimoku_high(prices,len-1,26,26) + ichimoku_high(prices,len-1,26,26)) / 2;
  return (tenkan > kijun) ? 1 : -1;
}
