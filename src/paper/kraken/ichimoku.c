#include <stdint.h>

int32_t ichimoku_signal(const int32_t *high, const int32_t *low, const int32_t *close, size_t n) {
    if (n < 52) return 0;
    int32_t tenkan = (high[n-9] + low[n-9]) / 2;
    int32_t kijun = (high[n-26] + low[n-26]) / 2;
    int32_t span_a = (tenkan + kijun) / 2;
    int32_t span_b = (high[n-52] + low[n-52]) / 2;
    if (close[n-1] > span_a && close[n-1] > span_b && tenkan > kijun) return 1;
    if (close[n-1] < span_a && close[n-1] < span_b && tenkan < kijun) return -1;
    return 0;
}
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
