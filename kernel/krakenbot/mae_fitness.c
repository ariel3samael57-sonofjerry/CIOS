#include <stddef.h>

double mae_fitness(const double *returns, size_t n, double base_fitness) {
  double peak = 0.0;
  double mae = 0.0;
  double equity = 0.0;
  for (size_t i = 0; i < n; ++i) {
    equity += returns[i];
    if (equity > peak) peak = equity;
    double dd = peak - equity;
    if (dd > mae) mae = dd;
  }
  return base_fitness / (1.0 + mae);
}
