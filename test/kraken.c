#include <stdint.h>
static uint64_t permute(uint64_t x, uint64_t seed) { return x ^ seed; }
int kraken_monte_carlo(uint64_t *data, int n, uint64_t iters) {
  uint64_t sum = 0;
  for (uint64_t i = 0; i < iters; i++) {
    uint64_t s = 0;
    for (int j = 0; j < n; j++) s += permute(data[j], i);
    sum += s;
  }
  return (int)(sum / iters);
}
