#include <stdint.h>

static double hurst_rs(const double *x, uint32_t n) {
    if (n < 2) return 0.5;
    double mean = 0.0;
    for (uint32_t i = 0; i < n; i++) mean += x[i];
    mean /= n;
    double adj = 0.0, maxd = 0.0, mind = 0.0, s = 0.0;
    for (uint32_t i = 0; i < n; i++) {
        adj += x[i] - mean;
        if (adj > maxd) maxd = adj;
        if (adj < mind) mind = adj;
        s += (x[i] - mean) * (x[i] - mean);
    }
    s = (s / n > 0.0) ? s / n : 1e-12;
    return (maxd - mind) / (s > 0.0 ? s : 1e-12);
}
#include <math.h>
static double hurst_rs(const double *x, int n) {
  if (n < 8) return 0.5;
  double m = 0; for (int i=0;i<n;i++) m+=x[i]; m/=n;
  double y=0, rmax=0, rmin=0, s=0;
  for (int i=0;i<n;i++) { y += x[i]-m; if (y>rmax) rmax=y; if (y<rmin) rmin=y; s += (x[i]-m)*(x[i]-m); }
  s = sqrt(s/n); if (s==0) return 0.5;
  return (rmax-rmin)/s / sqrt(n);
}
int regime_hurst_filter(const double *series, int len, double *out) {
  if (!series || len<8 || !out) return 0;
  *out = hurst_rs(series, len);
  return (*out > 0.5) ? 1 : -1;
}
