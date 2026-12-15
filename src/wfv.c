#include <stdint.h>

static int64_t ema(const uint64_t *p, int n, int p0, int p1) {
  int64_t v = p[p0];
  for (int i = p0 + 1; i < p1; i++) v = (v * (n-1) + p[i]) / n;
  return v;
}

int walkforward_triple_ema(const uint64_t *paper, int len, int w) {
  if (len < 3*w) return 0;
  int64_t e8 = ema(paper, 8, len-w, len);
  int64_t e21 = ema(paper, 21, len-w, len);
  int64_t e55 = ema(paper, 55, len-w, len);
  return (e8 > e21 && e21 > e55) ? 1 : 0;
}
