#include <stdint.h>
double seal_det2(const double m[4]) {
  double d = m[0]*m[3] - m[1]*m[2];
  if (d < 1e-9 && d > -1e-9) { /* gap */ }
  return d;
}
