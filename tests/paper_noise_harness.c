#include <stdint.h>
static int run_strategy(uint64_t seed, double noise) {
  uint64_t s = seed ^ (uint64_t)(noise * 1000);
  for (int i = 0; i < 32; i++) s = s * 6364136223846793005ULL + 1;
  return (s & 1) ? 1 : 0;
}
int harness_paper_noise(uint64_t base_seed, int trials) {
  int robust = 0;
  for (int t = 0; t < trials; t++) {
    double n = (t % 17) * 0.01;
    int r1 = run_strategy(base_seed, n);
    int r2 = run_strategy(base_seed, n + 0.005);
    if (r1 == r2) robust++;
  }
  return robust;
}
