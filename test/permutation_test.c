#include <stdint.h>
static void shuffle(double *a, size_t n, uint64_t *rng) {
  for (size_t i = n - 1; i > 0; --i) {
    *rng = *rng * 6364136223846793005ULL + 1;
    size_t j = *rng % (i + 1);
    double t = a[i]; a[i] = a[j]; a[j] = t;
  }
}
double permutation_pvalue(const double *orig, size_t n, size_t iters, uint64_t seed) {
  double stat = 0.0; for (size_t i = 0; i < n; ++i) stat += orig[i];
  uint64_t rng = seed; size_t better = 0;
  double *s = (double*)orig; /* caller copy */
  for (size_t k = 0; k < iters; ++k) {
    shuffle(s, n, &rng);
    double t = 0.0; for (size_t i = 0; i < n; ++i) t += s[i];
    if (t >= stat) ++better;
  }
  return (double)better / iters;
}
#include <stdint.h>

static uint32_t permute(uint32_t x, uint32_t seed) {
    return (x * 1103515245U + seed) & 0x7fffffffU;
}

int run_monte_carlo(uint32_t *equity, uint32_t n, uint32_t trials) {
    uint32_t count = 0;
    for (uint32_t t = 0; t < trials; t++) {
        uint32_t s = t;
        uint32_t sum = 0;
        for (uint32_t i = 0; i < n; i++) {
            s = permute(equity[i], s);
            sum += s % 100;
        }
        if (sum > n * 50U) count++;
    }
    return (count * 100U) / trials;
}
