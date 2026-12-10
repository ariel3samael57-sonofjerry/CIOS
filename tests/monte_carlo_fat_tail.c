#include <stdint.h>
static uint64_t rng_state = 0x123456789abcdef0ULL;
static uint64_t xorshift64(void) { rng_state ^= rng_state << 13; rng_state ^= rng_state >> 7; rng_state ^= rng_state << 17; return rng_state; }
static double fat_tail_sample(void) { uint64_t r = xorshift64(); return ((double)(r & 0xffffff) / 0xffffff - 0.5) * 4.0 + ((r >> 24) & 1 ? 3.0 : -3.0); }
int monte_carlo_stress(uint32_t trials, double* max_dd) {
  double equity = 10000.0; double peak = equity; *max_dd = 0.0;
  for (uint32_t i = 0; i < trials; i++) {
    double ret = fat_tail_sample() * 0.01;
    equity *= (1.0 + ret);
    if (equity > peak) peak = equity;
    double dd = (peak - equity) / peak;
    if (dd > *max_dd) *max_dd = dd;
  }
  return equity > 0.0;
}
