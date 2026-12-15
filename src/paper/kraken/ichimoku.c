#include <stdbool.h>

int ichimoku_above_cloud(uint64_t close, uint64_t span_a, uint64_t span_b) {
    uint64_t cloud_top = span_a > span_b ? span_a : span_b;
    uint64_t cloud_bot = span_a < span_b ? span_a : span_b;
    if (close > cloud_top) return 1;
    if (close < cloud_bot) return -1;
    return 0;
}

bool ichimoku_regime(double tenkan, double kijun, double span_a, double span_b, double price) {
    double cloud_top = span_a > span_b ? span_a : span_b;
    double cloud_bot = span_a > span_b ? span_b : span_a;
    if (price > cloud_top && tenkan > kijun) return true;
    if (price < cloud_bot && tenkan < kijun) return false;
    return false;
}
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
