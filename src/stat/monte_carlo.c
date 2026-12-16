#include <stdint.h>

static uint32_t xorshift32(uint32_t *s) {
  uint32_t x = *s;
  x ^= x << 13; x ^= x >> 17; x ^= x << 5;
  *s = x; return x;
}

int monte_carlo_perm_test(const double *obs, int n, int perms, uint32_t seed) {
  if (n < 2 || perms < 1) return -1;
  double sum = 0.0; for (int i = 0; i < n; i++) sum += obs[i];
  double mean = sum / n;
  int count = 0;
  for (int p = 0; p < perms; p++) {
    double s = 0.0; uint32_t st = seed ^ (uint32_t)p;
    for (int i = 0; i < n; i++) s += (xorshift32(&st) & 1) ? obs[i] : -obs[i];
    if (s >= mean) count++;
  }
  return count;
}
