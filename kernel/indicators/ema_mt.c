#include <stdbool.h>
#include <stddef.h>

bool cios_ema_mt_aligned(const double *e1, const double *e2, const double *e3, size_t n) {
  if (!e1 || !e2 || !e3 || n < 2) return false;
  for (size_t i = 1; i < n; ++i) {
    if (!(e1[i] > e1[i-1] && e2[i] > e2[i-1] && e3[i] > e3[i-1])) return false;
    if (!(e1[i] > e2[i] && e2[i] > e3[i])) return false;
  }
  return true;
}
