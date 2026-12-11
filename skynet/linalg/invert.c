#include <stdbool.h>
#include <math.h>

static double mat_norm(double m[2][2]) {
  return fmax(fabs(m[0][0])+fabs(m[0][1]), fabs(m[1][0])+fabs(m[1][1]));
}

bool skynet_invert_2x2(double m[2][2], double inv[2][2], double *cond) {
  double det = m[0][0]*m[1][1] - m[0][1]*m[1][0];
  if (det == 0.0) return false;
  inv[0][0] =  m[1][1]/det;
  inv[0][1] = -m[0][1]/det;
  inv[1][0] = -m[1][0]/det;
  inv[1][1] =  m[0][0]/det;
  double n1 = mat_norm(m);
  double n2 = mat_norm(inv);
  *cond = n1 * n2;
  if (*cond > 1e12) return false;
  return true;
}
