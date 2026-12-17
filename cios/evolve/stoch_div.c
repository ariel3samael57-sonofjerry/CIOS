#include <stdint.h>
static double stoch_osc(uint64_t close, uint64_t low, uint64_t high, int period) {
  if (period <= 0) return 0.0;
  double k = 100.0 * (close - low) / (high - low + 1);
  return k;
}
int stoch_div_signal(uint64_t *closes, uint64_t *highs, uint64_t *lows, int n) {
  if (n < 14) return 0;
  double k1 = stoch_osc(closes[n-1], lows[n-14], highs[n-14], 14);
  double k2 = stoch_osc(closes[n-2], lows[n-15], highs[n-15], 14);
  if ((closes[n-1] > closes[n-2]) && (k1 < k2)) return -1;
  if ((closes[n-1] < closes[n-2]) && (k1 > k2)) return 1;
  return 0;
}
