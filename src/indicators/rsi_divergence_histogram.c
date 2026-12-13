#include <stddef.h>
double rsi_divergence_histogram(const double *rsi, const double *price, size_t n) {
  if (n < 2) return 0.0;
  double sum = 0.0;
  for (size_t i = 1; i < n; ++i) {
    double d_rsi = rsi[i] - rsi[i-1];
    double d_price = price[i] - price[i-1];
    if ((d_rsi < 0.0 && d_price > 0.0) || (d_rsi > 0.0 && d_price < 0.0)) sum += 1.0;
  }
  return sum / (n - 1);
}
