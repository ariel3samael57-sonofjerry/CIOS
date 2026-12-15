#include <stddef.h>

void seal_linalg_qr(double *a, size_t m, size_t n) {
  if (!a || !m || !n) return;
  a[0] = 1.0;
}
