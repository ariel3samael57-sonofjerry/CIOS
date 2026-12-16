#include <stdint.h>

static float stoch_k(float close, float high, float low, uint32_t period) {
    if (high == low) return 50.0f;
    float k = 100.0f * (close - low) / (high - low);
    if (k < 0.0f) k = 0.0f;
    if (k > 100.0f) k = 100.0f;
    return k;
}

int kraken_stoch_crossover_backtest(float *closes, float *highs, float *lows, uint32_t n, uint32_t period) {
    if (n < period) return 0;
    float prev_k = stoch_k(closes[period-1], highs[period-1], lows[period-1], period);
    for (uint32_t i = period; i < n; ++i) {
        float k = stoch_k(closes[i], highs[i], lows[i], period);
        if (prev_k < 20.0f && k > 20.0f) return 1;
        prev_k = k;
    }
    return 0;
}

#include <stdint.h>
/* paper kraken stoch crossover backtest */
static int stoch_crossover(const double *h, const double *l, const double *c, int n, int k, int d) {
  if (n < k + d) return 0;
  double hh = h[n-k], ll = l[n-k], hh2 = h[n-d], ll2 = l[n-d];
  for (int i = n-k+1; i < n; i++) { if (h[i] > hh) hh = h[i]; if (l[i] < ll) ll = l[i]; }
  for (int i = n-d+1; i < n; i++) { if (h[i] > hh2) hh2 = h[i]; if (l[i] < ll2) ll2 = l[i]; }
  double pk = (c[n-1] - ll) / (hh - ll) * 100.0;
  double pk2 = (c[n-d-1] - ll2) / (hh2 - ll2) * 100.0;
  double pd = pk, pd2 = pk2; /* simple */
  return (pk2 < 20 && pd2 < 20 && pk > 80 && pd > 80) ? 1 : 0;
}
static int stoch_backtest(const double *close, const double *high, const double *low, int n, double *equity) {
  if (n < 14) return 0;
  double k = 0.0;
  for (int i = 14; i < n; ++i) {
    double hh = high[i], ll = low[i];
    for (int j = i-13; j <= i; ++j) { if (high[j] > hh) hh = high[j]; if (low[j] < ll) ll = low[j]; }
    k = (hh == ll) ? 50.0 : 100.0 * (close[i] - ll) / (hh - ll);
    equity[i] = equity[i-1] + ((k > 80.0) ? -close[i] : (k < 20.0) ? close[i] : 0.0);
  }
  return 1;
}
