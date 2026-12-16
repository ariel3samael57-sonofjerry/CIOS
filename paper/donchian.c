double donchian_breakout(const double *high, const double *low, double price, int n) {
  if (n < 1) return 0.0;
  double up = high[0], dn = low[0];
  for (int i = 1; i < n; ++i) {
    if (high[i] > up) up = high[i];
    if (low[i] < dn) dn = low[i];
  }
  if (price > up) return 1.0;
  if (price < dn) return -1.0;
  return 0.0;
}
#include "paper.h"

/* paper-only Donchian breakout; no mainnet, no keys, no live */
int donchian_breakout(const double *high, const double *low, size_t n, double price) {
    if (!high || !low || n == 0) return 0;
    double upper = high[0], lower = low[0];
    for (size_t i = 1; i < n; ++i) {
        if (high[i] > upper) upper = high[i];
        if (low[i] < lower) lower = low[i];
    }
    if (price > upper) return 1;
    if (price < lower) return -1;
    return 0;
}

typedef struct {
    double upper;
    double lower;
    double middle;
} donchian_t;

donchian_t donchian_channel(const double *high, const double *low, int len, int period) {
    donchian_t d = {0.0, 0.0, 0.0};
    if (len < period || period < 1) return d;
    double hi = high[len-1];
    double lo = low[len-1];
    for (int i = 1; i < period && i < len; ++i) {
        if (high[len-1-i] > hi) hi = high[len-1-i];
        if (low[len-1-i] < lo) lo = low[len-1-i];
    }
    d.upper = hi; d.lower = lo; d.middle = (hi + lo) * 0.5; return d;
}
