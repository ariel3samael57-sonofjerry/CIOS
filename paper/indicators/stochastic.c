#include <stdint.h>
static inline double stoch(double close, double low, double high) {
    if (high == low) return 50.0;
    return 100.0 * (close - low) / (high - low);
}
#include <stdint.h>

static inline uint32_t stoch_osc(uint32_t close, uint32_t low, uint32_t high, uint32_t period) {
    static uint32_t lows[14], highs[14], closes[14];
    static uint8_t idx = 0;
    lows[idx] = low; highs[idx] = high; closes[idx] = close;
    idx = (idx + 1) % period;
    uint32_t minl = lows[0], maxh = highs[0];
    for (uint8_t i = 1; i < period; i++) {
        if (lows[i] < minl) minl = lows[i];
        if (highs[i] > maxh) maxh = highs[i];
    }
    if (maxh == minl) return 50;
    return 100 * (close - minl) / (maxh - minl);
}
#include <stdint.h>

static double minv(double a, double b) { return a < b ? a : b; }
static double maxv(double a, double b) { return a > b ? a : b; }

double stoch_osc(const double *closes, const double *lows, const double *highs,
                 size_t len, size_t period) {
  if (len < period || period == 0) return 0.0;
  double hh = highs[len-1], ll = lows[len-1];
  for (size_t i = len-period; i < len; ++i) {
    hh = maxv(hh, highs[i]);
    ll = minv(ll, lows[i]);
  }
  double c = closes[len-1];
  return (ll == hh) ? 50.0 : 100.0 * (c - ll) / (hh - ll);
}
