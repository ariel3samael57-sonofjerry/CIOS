#include <stddef.h>
static double sma(const double *v, size_t n, size_t p) {
  double s = 0.0; for (size_t i = n - p; i < n; i++) s += v[i]; return s / p;
}
double stoch_osc(const double *h, const double *l, const double *c, size_t n, int p, double *k, double *d) {
  if (n < (size_t)p) return 0.0;
  double hh = h[n-1], ll = l[n-1];
  for (int i = 1; i < p; i++) { if (h[n-i] > hh) hh = h[n-i]; if (l[n-i] < ll) ll = l[n-i]; }
  *k = (hh == ll) ? 50.0 : 100.0 * (c[n-1] - ll) / (hh - ll);
  static double ks[14]; ks[n % 14] = *k; *d = (n >= 14) ? sma(ks, 14, 3) : *k;
  return *k;
}
