#include <stddef.h>
double cios_rolling_beta(const double *r, const double *m, size_t n, size_t w) {
  if (n < w || w < 2) return 0.0;
  double sum_r = 0, sum_m = 0, sum_rr = 0, sum_mm = 0, sum_rm = 0;
  for (size_t i = n - w; i < n; ++i) {
    sum_r += r[i]; sum_m += m[i];
    sum_rr += r[i]*r[i]; sum_mm += m[i]*m[i]; sum_rm += r[i]*m[i];
  }
  double cov = (sum_rm - sum_r*sum_m/w) / (w-1);
  double var = (sum_mm - sum_m*sum_m/w) / (w-1);
  return var > 0 ? cov / var : 0.0;
}
