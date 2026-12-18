double cmf(const double *h, const double *l, const double *c, const double *v, int n, int len) {
  if (len < n) return 0.0;
  double num = 0.0, den = 0.0;
  for (int i = len - n; i < len; i++) {
    double mfm = ((c[i] - l[i]) - (h[i] - c[i])) / (h[i] - l[i] + 1e-12);
    num += mfm * v[i];
    den += v[i];
  }
  return den > 0.0 ? num / den : 0.0;
}
#include <stdint.h>

double cmf(const double *high, const double *low, const double *close,
           const double *volume, size_t n, size_t len) {
    if (n == 0 || len < n) return 0.0;
    double sum_mfv = 0.0, sum_vol = 0.0;
    for (size_t i = len - n; i < len; ++i) {
        double h = high[i], l = low[i], c = close[i], v = volume[i];
        double mfm = (h == l) ? 0.0 : (((c - l) - (h - c)) / (h - l));
        sum_mfv += mfm * v;
        sum_vol += v;
    }
    return (sum_vol == 0.0) ? 0.0 : (sum_mfv / sum_vol);
}
