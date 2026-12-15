#include "cios.h"

int rsi_divergence_filter(const price_series_t *p, const rsi_series_t *r) {
  if (p->len < 3 || r->len < 3) return 0;
  int phh = p->v[p->len-1] > p->v[p->len-3] && p->v[p->len-2] < p->v[p->len-1];
  int rlh = r->v[r->len-1] < r->v[r->len-3] && r->v[r->len-2] > r->v[r->len-1];
  int pll = p->v[p->len-1] < p->v[p->len-3] && p->v[p->len-2] > p->v[p->len-1];
  int rhh = r->v[r->len-1] > r->v[r->len-3] && r->v[r->len-2] < r->v[r->len-1];
  return (phh && rlh) || (pll && rhh);
}
