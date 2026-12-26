#include <math.h>
static double cci_zero_cross(const double *tp, int n) {
  if (n < 20) return 0.0;
  double sma = 0.0, md = 0.0;
  for (int i = 0; i < n; i++) sma += tp[i];
  sma /= n;
  for (int i = 0; i < n; i++) md += fabs(tp[i] - sma);
  double cci = (tp[n-1] - sma) / (0.015 * md / n);
  return (cci > 0.0 && tp[n-2] <= 0.0) ? 1.0 : 0.0;
}
