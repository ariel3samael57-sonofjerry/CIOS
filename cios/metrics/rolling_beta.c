#include <stddef.h>
double cios_rolling_beta(const double *x, const double *y, size_t n, size_t w) {
  if (!x || !y || n < w || w < 2) return 0.0;
  double sumx=0, sumy=0, sumxy=0, sumx2=0;
  for (size_t i = n-w; i < n; ++i) {
    sumx += x[i]; sumy += y[i];
    sumxy += x[i]*y[i]; sumx2 += x[i]*x[i];
  }
  double cov = (sumxy - sumx*sumy/w) / (w-1);
  double var = (sumx2 - sumx*sumx/w) / (w-1);
  return var > 0 ? cov/var : 0.0;
}
