#include <stdint.h>

int32_t donchian_signal(const int32_t *hi, const int32_t *lo, int n, int p) {
    if (n < p) return 0;
    int32_t u = hi[0], l = lo[0];
    for (int i = 1; i < p; ++i) {
        if (hi[i] > u) u = hi[i];
        if (lo[i] < l) l = lo[i];
    }
    if (hi[n-1] > u) return 1;
    if (lo[n-1] < l) return -1;
    return 0;
}
#include <stdint.h>

int donchian_breakout(int period, const int32_t *high, const int32_t *low, const int32_t *close, int n) {
  if (n < period) return 0;
  int32_t hh = high[0];
  int32_t ll = low[0];
  for (int i = 1; i < period; i++) {
    if (high[i] > hh) hh = high[i];
    if (low[i] < ll) ll = low[i];
  }
  if (close[n-1] > hh) return 1;
  if (close[n-1] < ll) return -1;
  return 0;
}

static inline uint32_t donchian_width(uint32_t *high, uint32_t *low, size_t n) {
    if (!n) return 0;
    uint32_t hi = high[0], lo = low[0];
    for (size_t i = 1; i < n; i++) {
        if (high[i] > hi) hi = high[i];
        if (low[i] < lo) lo = low[i];
    }
    return hi - lo;
}

int donchian_breakout(uint32_t price, uint32_t *high, uint32_t *low, size_t n) {
    uint32_t w = donchian_width(high, low, n);
    uint32_t hi = high[0];
    for (size_t i = 1; i < n; i++) if (high[i] > hi) hi = high[i];
    return (price > hi) && (w > 0);
}
#include <stdint.h>
/* paper-only Donchian breakout (no mainnet) */
int donchian_breakout(const int32_t *hi, const int32_t *lo, int n, int32_t p) {
    if (n < 2) return 0;
    int32_t u = hi[0], l = lo[0];
    for (int i = 1; i < n; ++i) { if (hi[i] > u) u = hi[i]; if (lo[i] < l) l = lo[i]; }
    if (p > u) return 1;
    if (p < l) return -1;
    return 0;
}
