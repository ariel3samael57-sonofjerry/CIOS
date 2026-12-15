#include <stddef.h>

void seal_linreg(const double *x, const double *y, size_t n, double *m, double *b) {
  double sx = 0, sy = 0, sxy = 0, sx2 = 0;
  for (size_t i = 0; i < n; i++) {
    sx += x[i];
    sy += y[i];
    sxy += x[i] * y[i];
    sx2 += x[i] * x[i];
  }
  double den = n * sx2 - sx * sx;
  if (den == 0) {
    *m = 0;
    *b = 0;
    return;
  }
  *m = (n * sxy - sx * sy) / den;
  *b = (sy - *m * sx) / n;
}
