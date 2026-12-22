#include <stddef.h>
double stoch_osc(const double *close, const double *low, const double *high, size_t n, int period) {
  if (!close || !low || !high || n < (size_t)period || period < 1) return 0.0;
  double hh = high[0], ll = low[0];
  for (int i = 1; i < period; ++i) {
    if (high[i] > hh) hh = high[i];
    if (low[i] < ll) ll = low[i];
  }
  double c = close[period-1];
  if (hh == ll) return 50.0;
  return 100.0 * (c - ll) / (hh - ll);
}
#include <stdint.h>

double stoch_oscillator(double high, double low, double close) {
    if (high == low) return 50.0;
    double k = ((close - low) / (high - low)) * 100.0;
    if (k < 0.0) k = 0.0;
    if (k > 100.0) k = 100.0;
    return k;
}
