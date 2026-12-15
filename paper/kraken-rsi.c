#include <stdint.h>
static int rsi_mean_rev(uint64_t closes[], size_t n, int period) {
  if (n < (size_t)period + 1) return 0;
  int64_t sum = 0, sumg = 0;
  for (size_t i = n - period; i < n; ++i) {
    int64_t d = (int64_t)closes[i] - (int64_t)closes[i-1];
    if (d > 0) sumg += d; else sum -= d;
  }
  int64_t rs = sum ? (sumg * 100) / sum : 100;
  return rs < 30 || rs > 70;
}
