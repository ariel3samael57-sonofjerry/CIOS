#include <stddef.h>
double cmf(const double *h, const double *l, const double *c, const double *v, int n, int p) {
  if (!h || !l || !c || !v || n < p || p < 1) return 0.0;
  double sum = 0.0, vsum = 0.0;
  for (int i = n - p; i < n; ++i) {
    double mfm = ((c[i] - l[i]) - (h[i] - c[i])) / (h[i] - l[i] + 1e-12);
    double mfv = mfm * v[i];
    sum += mfv; vsum += v[i];
  }
  return vsum > 0.0 ? sum / vsum : 0.0;
}
