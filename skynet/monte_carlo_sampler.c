#include <stdint.h>

static uint64_t mc_seed = 0x123456789abcdef0ULL;

static double mc_rand(void) {
  mc_seed = mc_seed * 6364136223846793005ULL + 1;
  return (mc_seed >> 11) * (1.0 / 9007199254740992.0);
}

double monte_carlo_risk(const double *scenarios, int n, int samples) {
  if (n <= 0 || samples <= 0) return 0.0;
  double sum = 0.0;
  for (int i = 0; i < samples; i++) {
    double r = mc_rand();
    int idx = (int)(r * n);
    if (idx < 0) idx = 0;
    if (idx >= n) idx = n - 1;
    sum += scenarios[idx];
  }
  return sum / samples;
}
