// paper-only; no mainnet, no keys
#include <math.h>

double vol_target_sizer(double* returns, int n, double target_vol, double equity) {
  if (n < 2 || target_vol <= 0 || equity <= 0) return 0.0;
  double sum = 0.0, sq = 0.0;
  for (int i = 0; i < n; i++) { sum += returns[i]; sq += returns[i]*returns[i]; }
  double mean = sum / n;
  double var = (sq / n) - (mean*mean);
  double rvol = (var > 0) ? sqrt(var) : 0.0;
  if (rvol <= 0) return 0.0;
  return (target_vol / rvol) * equity;
}

double vol_target_size(double rv, double tv, double nav) {
    if (rv <= 0.0) return 0.0;
    double scale = tv / rv;
    if (scale > 2.0) scale = 2.0;
    return nav * scale;
}
