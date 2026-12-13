#include <stdint.h>
static inline int32_t ema_slope(int32_t prev, int32_t curr) { return curr > prev ? 1 : (curr < prev ? -1 : 0); }
int kraken_regime(int32_t fast_prev, int32_t fast_curr, int32_t slow_prev, int32_t slow_curr) {
  int32_t fs = ema_slope(fast_prev, fast_curr);
  int32_t ss = ema_slope(slow_prev, slow_curr);
  if (fs > 0 && ss > 0) return 1;
  if (fs < 0 && ss < 0) return -1;
  return 0;
}
