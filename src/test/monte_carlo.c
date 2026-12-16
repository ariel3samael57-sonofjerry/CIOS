#include <stdint.h>

static uint64_t rng_state = 0x123456789abcdef0ULL;

static uint32_t rng_next(void) {
    rng_state = rng_state * 6364136223846793005ULL + 1;
    return (uint32_t)(rng_state >> 32);
}

void monte_carlo_generate_scenarios(uint32_t *scenarios, int n, uint32_t base_risk) {
    for (int i = 0; i < n; i++) {
        uint32_t r = rng_next();
        scenarios[i] = base_risk + (r % 1000) - 500;
    }
}

/* paper-only Monte-Carlo permutation test */
double mc_perm_test(const double *r, unsigned n, unsigned perms) {
  double orig = 0.0; for (unsigned i=0;i<n;i++) orig += r[i];
  unsigned better = 0;
  for (unsigned p=0;p<perms;p++) {
    double s = 0.0;
    for (unsigned i=0;i<n;i++) {
      unsigned j = (i*1103515245U + 12345U) % n;
      s += r[j];
    }
    if (s >= orig) better++;
  }
  return (double)better / (double)perms;
}
#include <stdint.h>

static uint32_t xorshift32(uint32_t *s) {
    uint32_t x = *s;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    *s = x;
    return x;
}

double monte_carlo_permutation(const double *r, int n, int perms, uint32_t seed) {
    double orig = 0.0;
    for (int i = 0; i < n; i++) orig += r[i];
    int better = 0;
    uint32_t s = seed;
    for (int p = 0; p < perms; p++) {
        double sum = 0.0;
        for (int i = 0; i < n; i++) sum += r[xorshift32(&s) % n];
        if (sum >= orig) better++;
    }
    return (double)better / perms;
}
#include <stdint.h>

/* paper-only Monte Carlo robustness tester for evolve strategies */
int monte_carlo_run(uint32_t slices, uint32_t trials) {
    if (slices == 0 || trials == 0) return -1;
    /* TODO: load BTC/USDT slices, run paper evolve, collect stats */
    return 0;
}
