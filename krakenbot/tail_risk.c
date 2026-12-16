#include <math.h>
double tail_risk_estimator(const double *r, int n, double a) {
  if (n <= 0 || a <= 0.0 || a >= 1.0) return 0.0;
  int k = (int)(n * a);
  if (k < 1) k = 1;
  double s = 0.0;
  for (int i = 0; i < k; i++) s += r[i];
  return -s / k;
}
