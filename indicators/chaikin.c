double cios_chaikin_mf(double h, double l, double c, double v) {
  if (h == l) return 0.0;
  double mfm = ((c - l) - (h - c)) / (h - l);
  return mfm * v;
}
#include <stddef.h>

double cios_chaikin_money_flow(const double *h, const double *l, const double *c, const double *v, int n, int len) {
    if (!h || !l || !c || !v || n <= 0 || len < n) return 0.0;
    double sum_mfv = 0.0, sum_vol = 0.0;
    for (int i = len - n; i < len; ++i) {
        double denom = h[i] - l[i];
        double mfm = (denom != 0.0) ? (((c[i] - l[i]) - (h[i] - c[i])) / denom) : 0.0;
        double mfv = mfm * v[i];
        sum_mfv += mfv;
        sum_vol += v[i];
    }
    return (sum_vol != 0.0) ? (sum_mfv / sum_vol) : 0.0;
}
