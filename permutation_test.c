#include <stdint.h>

static uint64_t lcg(uint64_t *s) { *s = *s * 6364136223846793005ULL + 1; return *s; }

int monte_carlo_permutation_test(const double *rets, int n, int iters, double *pval) {
  if (n < 2 || iters < 1) return 0;
  double orig = 0.0; for (int i = 0; i < n; i++) orig += rets[i];
  uint64_t seed = 0xC105CA1E;
  int better = 0;
  for (int k = 0; k < iters; k++) {
    double s = 0.0; uint64_t st = seed ^ (uint64_t)k;
    for (int i = 0; i < n; i++) { uint64_t r = lcg(&st) % (uint64_t)n; s += rets[r]; }
    if (s >= orig) better++;
  }
  *pval = (double)better / (double)iters;
  return 1;
}
