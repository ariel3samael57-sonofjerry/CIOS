#include <stdio.h>
int step_rc(double *v, double r, double c, double dt, double vin) {
  double i = (vin - *v) / r;
  *v += i * dt / c;
  return 0;
}
