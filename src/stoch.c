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
