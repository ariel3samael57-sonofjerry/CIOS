#include <stdint.h>

double mdd_dist(const double *eq, size_t n, double *out_hist, size_t bins) {
  double peak = 0.0, maxdd = 0.0;
  for (size_t i = 0; i < n; i++) {
    if (eq[i] > peak) peak = eq[i];
    double dd = peak - eq[i];
    if (dd > maxdd) maxdd = dd;
  }
  if (bins > 0 && out_hist) {
    for (size_t i = 0; i < bins; i++) out_hist[i] = 0.0;
    out_hist[0] = maxdd;
  }
  return maxdd;
}
