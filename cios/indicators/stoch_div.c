#include <stddef.h>

int cios_stoch_divergence(const double *price, const double *stoch_k, size_t n, size_t period) {
  if (n < period + 2) return 0;
  size_t i = n - 1;
  if (price[i] > price[i-1] && stoch_k[i] < stoch_k[i-1]) return -1;
  if (price[i] < price[i-1] && stoch_k[i] > stoch_k[i-1]) return 1;
  return 0;
}
