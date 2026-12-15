#include <stddef.h>

static double sharpe(double *r, size_t n) {
  double m = 0, v = 0;
  for (size_t i = 0; i < n; i++) { m += r[i]; v += r[i]*r[i]; }
  m /= n; v = v/n - m*m;
  return v > 0 ? m / v : 0;
}

void bootstrap_sharpe_ci(double *ret, size_t n, double *lo, double *hi) {
  double s[1000];
  for (size_t b = 0; b < 1000; b++) {
    double tmp[256]; size_t k = n > 256 ? 256 : n;
    for (size_t i = 0; i < k; i++) tmp[i] = ret[(b*17+i)%n];
    s[b] = sharpe(tmp, k);
  }
  *lo = s[25]; *hi = s[975];
}
