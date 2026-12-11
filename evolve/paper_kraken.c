#include <stdint.h>
static inline uint32_t stoch_rsi(uint32_t closes[14], uint32_t high[14], uint32_t low[14]) {
    uint32_t min_low = low[0], max_high = high[0];
    for (int i = 1; i < 14; i++) { if (low[i] < min_low) min_low = low[i]; if (high[i] > max_high) max_high = high[i]; }
    uint32_t rsi = ((closes[13] - min_low) * 100) / (max_high - min_low + 1);
    return (rsi > 70) ? 1 : (rsi < 30) ? 2 : 0;
}
int paper_evolve_step(uint32_t closes[14], uint32_t high[14], uint32_t low[14]) {
    uint32_t sig = stoch_rsi(closes, high, low);
    return (sig == 1) ? -1 : (sig == 2) ? 1 : 0;
}
#include <stdbool.h>
bool paper_kraken_stoch_xover(double k, double d, bool paper) {
  if (!paper) return false;
  if (k > 80.0 && d > 80.0) return false;
  return (k > d) && (k - d > 0.5);
}
