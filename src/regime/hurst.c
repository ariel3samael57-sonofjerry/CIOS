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
