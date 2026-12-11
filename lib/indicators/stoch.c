#include <stddef.h>

static double sma(const double *x, size_t i, int p) {
  double s = 0.0;
  for (int j = 0; j < p && i >= (size_t)j; j++) s += x[i - j];
  return s / p;
}

void stoch(const double *h, const double *l, const double *c, size_t n,
           int kp, int dp, double *pk, double *pd, int *cross) {
  for (size_t i = kp - 1; i < n; i++) {
    double hh = h[i], ll = l[i];
    for (int j = 1; j < kp; j++) {
      if (h[i - j] > hh) hh = h[i - j];
      if (l[i - j] < ll) ll = l[i - j];
    }
    pk[i] = 100.0 * (c[i] - ll) / (hh - ll);
  }
  for (size_t i = kp + dp - 2; i < n; i++) {
    pd[i] = sma(pk, i, dp);
    cross[i] = (pk[i] > pd[i] && pk[i - 1] <= pd[i - 1]) ? 1 :
               (pk[i] < pd[i] && pk[i - 1] >= pd[i - 1]) ? -1 : 0;
  }
}
