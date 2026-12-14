#include <stddef.h>

double obv_divergence(const double *close, const double *vol, size_t n) {
  if (n < 2) return 0.0;
  double obv = 0.0;
  for (size_t i = 1; i < n; ++i) {
    if (close[i] > close[i-1]) obv += vol[i];
    else if (close[i] < close[i-1]) obv -= vol[i];
  }
  double price_trend = close[n-1] - close[0];
  if ((price_trend > 0.0 && obv < 0.0) || (price_trend < 0.0 && obv > 0.0)) return 1.0;
  return 0.0;
}
