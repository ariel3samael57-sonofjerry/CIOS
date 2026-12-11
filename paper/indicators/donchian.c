int donchian_breakout(const double *p, int n, int period, double *hi, double *lo) {
  if (n < period) return 0;
  double h = p[n-period], l = p[n-period];
  for (int i = n-period+1; i < n; ++i) {
    if (p[i] > h) h = p[i];
    if (p[i] < l) l = p[i];
  }
  *hi = h; *lo = l;
  return (p[n-1] > h) ? 1 : (p[n-1] < l) ? -1 : 0;
}

#include <stdint.h>

static inline int32_t donchian_breakout(const int32_t *hi, const int32_t *lo, int32_t close, int n) {
    int32_t maxh = hi[0];
    int32_t minl = lo[0];
    for (int i = 1; i < n; i++) {
        if (hi[i] > maxh) maxh = hi[i];
        if (lo[i] < minl) minl = lo[i];
    }
    if (close > maxh) return 1;
    if (close < minl) return -1;
    return 0;
}
#include <stdint.h>

typedef struct {
    int64_t upper;
    int64_t lower;
} donchian_t;

static donchian_t donchian_breakout(const int64_t *high, const int64_t *low, size_t n, size_t period) {
    donchian_t d = {0};
    if (n < period) return d;
    for (size_t i = n - period; i < n; ++i) {
        if (high[i] > d.upper) d.upper = high[i];
        if (low[i] < d.lower || d.lower == 0) d.lower = low[i];
    }
    return d;
}
