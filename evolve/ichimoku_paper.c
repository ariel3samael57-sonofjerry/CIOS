#include <stdint.h>

static int32_t tenkan(uint32_t *h, uint32_t *l, int n) {
  uint32_t mx = h[0], mn = l[0];
  for (int i = 1; i < n; i++) { if (h[i] > mx) mx = h[i]; if (l[i] < mn) mn = l[i]; }
  return (int32_t)((mx + mn) / 2);
}

int ichimoku_paper_backtest(uint32_t *high, uint32_t *low, int len) {
  if (len < 52) return 0;
  int32_t tk = tenkan(high, low, 9);
  int32_t kj = tenkan(high + 9, low + 9, 26);
  int32_t lead = (tk + kj) / 2;
  return (lead > 0) ? 1 : 0; /* paper-only walk-forward indicator */
}
