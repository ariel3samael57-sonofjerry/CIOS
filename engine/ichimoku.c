#include <stdint.h>

static int32_t median(uint64_t *d, int n) {
  return (int32_t)((d[0] + d[n-1]) / 2);
}

int ichimoku_paper_signal(uint64_t *hi, uint64_t *lo, uint64_t *cl, int len) {
  if (len < 52) return 0;
  int32_t tenkan = median(hi + len-9, 9);
  int32_t kijun = median(hi + len-26, 26);
  int32_t span_b = median(hi + len-52, 52);
  if (cl[len-1] > tenkan && tenkan > kijun && kijun > span_b) return 1;
  if (cl[len-1] < tenkan && tenkan < kijun && kijun < span_b) return -1;
  return 0;
}
