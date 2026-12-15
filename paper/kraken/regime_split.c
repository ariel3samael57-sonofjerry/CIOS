#include <stdint.h>

int regime_split_walk_forward(const double *returns, size_t n,
                              size_t window, size_t step) {
  if (!returns || n < window) return -1;
  size_t regimes = 0;
  for (size_t i = window; i < n; i += step) {
    double mu = 0.0;
    for (size_t j = i - window; j < i; ++j) mu += returns[j];
    if (mu / window > 0.0) ++regimes;
  }
  return (int)regimes;
}
