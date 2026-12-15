#include <stddef.h>

int donchian_breakout(const double *high, const double *low, size_t len, int period, double *upper, double *lower, int *signal) {
    if (!high || !low || !upper || !lower || !signal || len < (size_t)period || period < 1) return 0;
    double hh = high[0], ll = low[0];
    for (int i = 1; i < period && i < (int)len; ++i) {
        if (high[i] > hh) hh = high[i];
        if (low[i] < ll) ll = low[i];
    }
    *upper = hh; *lower = ll;
    *signal = (high[len-1] > hh) ? 1 : ((low[len-1] < ll) ? -1 : 0);
    return 1;
}
#include <stdint.h>

double donchian_breakout(const double *high, const double *low, int n, double price) {
	double u = high[0], l = low[0];
	for (int i = 1; i < n; i++) {
		if (high[i] > u) u = high[i];
		if (low[i] < l) l = low[i];
	}
	if (price > u) return 1.0;
	if (price < l) return -1.0;
	return 0.0;
}
#include <stddef.h>
int donchian_breakout(const double *hi, const double *lo, const double *close, size_t n, size_t p, int *sig) {
  if (!hi || !lo || !close || !sig || n < p || p < 2) return 0;
  double uh = hi[0], lh = lo[0];
  for (size_t i = 1; i < p; ++i) { if (hi[i] > uh) uh = hi[i]; if (lo[i] < lh) lh = lo[i]; }
  for (size_t i = p; i < n; ++i) {
    if (hi[i] > uh) *sig = 1; else if (lo[i] < lh) *sig = -1; else *sig = 0;
    if (hi[i-p] == uh) { uh = hi[i-p+1]; for (size_t j = i-p+2; j <= i; ++j) if (hi[j] > uh) uh = hi[j]; }
    if (lo[i-p] == lh) { lh = lo[i-p+1]; for (size_t j = i-p+2; j <= i; ++j) if (lo[j] < lh) lh = lo[j]; }
    ++sig;
  }
  return 1;
}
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
