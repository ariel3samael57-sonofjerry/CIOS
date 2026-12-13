#include <math.h>
double cci_slope_filter(const double *cci, int n, double thresh) {
  if (n < 2) return 0.0;
  double slope = (cci[n-1] - cci[n-2]) / 1.0;
  return fabs(slope) > thresh ? slope : 0.0;
}
