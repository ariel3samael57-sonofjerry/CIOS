#include <stdint.h>

static double mc_equity(double start, double fee, uint32_t steps) {
  double eq = start;
  for (uint32_t i = 0; i < steps; i++) {
    eq *= (1.0 - fee);
  }
  return eq;
}

void mc_bootstrap(uint32_t runs, double fmin, double fmax) {
  for (uint32_t r = 0; r < runs; r++) {
    double f = fmin + ((fmax - fmin) * (r & 1));
    mc_equity(100.0, f, 100);
  }
}
