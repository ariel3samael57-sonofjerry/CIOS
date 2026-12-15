double rolling_beta(const double *asset, const double *market, int len, int window) {
  if (len < window || window < 2) return 0.0;
  double sum_m = 0, sum_a = 0, sum_mm = 0, sum_am = 0;
  for (int i = len - window; i < len; ++i) {
    sum_m += market[i];
    sum_a += asset[i];
    sum_mm += market[i] * market[i];
    sum_am += asset[i] * market[i];
  }
  double mean_m = sum_m / window;
  double mean_a = sum_a / window;
  double var_m = sum_mm / window - mean_m * mean_m;
  double cov = sum_am / window - mean_a * mean_m;
  return var_m > 0.0 ? cov / var_m : 0.0;
}
#include <stddef.h>

double cios_rolling_beta(const double *x, const double *y, size_t n, size_t win) {
    if (n < 2 || win < 2 || win > n) return 0.0;
    double sumx = 0, sumy = 0, sumxy = 0, sumx2 = 0;
    for (size_t i = n - win; i < n; ++i) {
        sumx += x[i];
        sumy += y[i];
        sumxy += x[i] * y[i];
        sumx2 += x[i] * x[i];
    }
    double cov = (sumxy - sumx * sumy / win);
    double var = (sumx2 - sumx * sumx / win);
    return var > 0 ? cov / var : 0.0;
}

double cios_rolling_beta(const double *a, const double *m, size_t n, size_t w) {
    if (n < w || w < 2) return 0.0;
    double sum_a = 0.0, sum_m = 0.0, sum_am = 0.0, sum_mm = 0.0;
    for (size_t i = n - w; i < n; ++i) {
        sum_a += a[i];
        sum_m += m[i];
        sum_am += a[i] * m[i];
        sum_mm += m[i] * m[i];
    }
    double cov = (sum_am - sum_a * sum_m / w) / (w - 1);
    double var = (sum_mm - sum_m * sum_m / w) / (w - 1);
    return var > 0.0 ? cov / var : 0.0;
}
