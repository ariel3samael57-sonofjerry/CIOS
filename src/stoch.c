#include <stddef.h>

double cios_stoch_k(const double *high, const double *low, const double *close, size_t len, int period) {
    if (!high || !low || !close || len < (size_t)period || period <= 0) return 0.0;
    double hh = high[len-1], ll = low[len-1];
    for (int i = 1; i < period && i < (int)len; ++i) {
        if (high[len-1-i] > hh) hh = high[len-1-i];
        if (low[len-1-i] < ll) ll = low[len-1-i];
    }
    double denom = hh - ll;
    return denom > 0.0 ? 100.0 * (close[len-1] - ll) / denom : 50.0;
}
#include <stdint.h>

double stoch_osc(const double *high, const double *low, const double *close,
                 uint32_t len, uint32_t k_period) {
  if (len < k_period || k_period == 0) return 50.0;
  double hh = high[0], ll = low[0];
  for (uint32_t i = 1; i < k_period && i < len; ++i) {
    if (high[i] > hh) hh = high[i];
    if (low[i] < ll) ll = low[i];
  }
  if (hh == ll) return 50.0;
  return ((close[k_period-1] - ll) / (hh - ll)) * 100.0;
}
static double stoch_k(double close, double low, double high) {
	if (high == low) return 50.0;
	return 100.0 * (close - low) / (high - low);
}
static double stoch_d(double k[3]) {
	return (k[0] + k[1] + k[2]) / 3.0;
}
