#include <stdint.h>
double cmf_paper(const double *h, const double *l, const double *c, const double *v, int n, int p) {
  if (n < p) return 0.0;
  double num = 0.0, den = 0.0;
  for (int i = n - p; i < n; ++i) {
    double mfm = ((c[i] - l[i]) - (h[i] - c[i])) / (h[i] - l[i] + 1e-12);
    num += mfm * v[i];
    den += v[i];
  }
  return den > 0.0 ? num / den : 0.0;
}
