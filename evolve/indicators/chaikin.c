double cios_chaikin(double *h, double *l, double *c, double *v, int n, int len) {
  if (n < 1 || len < n) return 0.0;
  double num = 0.0, den = 0.0;
  for (int i = len - n; i < len; i++) {
    double hl = h[i] - l[i];
    double mfm = hl > 0.0 ? (((c[i] - l[i]) - (h[i] - c[i])) / hl) * v[i] : 0.0;
    num += mfm;
    den += v[i];
  }
  return den > 0.0 ? num / den : 0.0;
}
#include <stdint.h>

double cmf(const double *high, const double *low, const double *close,
           const double *vol, int n, int len) {
    if (n < 1 || len < n) return 0.0;
    double num = 0.0, den = 0.0;
    for (int i = len - n; i < len; ++i) {
        double mfm = ((close[i] - low[i]) - (high[i] - close[i])) /
                     (high[i] - low[i] + 1e-12);
        num += mfm * vol[i];
        den += vol[i];
    }
    return den > 0.0 ? num / den : 0.0;
}
