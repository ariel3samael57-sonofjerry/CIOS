#include <stdbool.h>

bool skynet_linalg_invert_2x2(const double m[4], double inv[4]) {
  double det = m[0]*m[3] - m[1]*m[2];
  if (det == 0) return false;
  double idet = 1.0 / det;
  inv[0] = m[3] * idet;
  inv[1] = -m[1] * idet;
  inv[2] = -m[2] * idet;
  inv[3] = m[0] * idet;
  return true;
}
