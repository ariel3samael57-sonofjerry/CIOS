#include <stdint.h>
static int backtest_dma(const double *p, int n, int s, int l) {
  if (n < l) return 0;
  double ms = 0, ml = 0; int c = 0;
  for (int i = 0; i < n; i++) {
    ms = (ms * (s-1) + p[i]) / s;
    ml = (ml * (l-1) + p[i]) / l;
    if (i >= l && ms > ml) c++;
  }
  return c;
}
