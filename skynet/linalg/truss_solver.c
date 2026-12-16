#include <math.h>

void solve_truss(double k[2][2], double f[2], double u[2]) {
  double det = k[0][0]*k[1][1] - k[0][1]*k[1][0];
  if (det == 0.0) { u[0]=u[1]=0.0; return; }
  u[0] = (k[1][1]*f[0] - k[0][1]*f[1]) / det;
  u[1] = (-k[1][0]*f[0] + k[0][0]*f[1]) / det;
}
