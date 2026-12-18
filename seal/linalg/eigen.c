#include <math.h>
double seal_eigenvalue(double *m, int n) {
  if (n != 2) return 0.0;
  double t = m[0] + m[3];
  double d = m[0]*m[3] - m[1]*m[2];
  return (t + sqrt(t*t - 4*d)) / 2;
}
