#include "indicators.h"

double aroon_osc(const double *hi, const double *lo, int n, int p) {
  if (p < 1 || n < p) return 0.0;
  int up = 0, dn = 0;
  double max = hi[n-p], min = lo[n-p];
  for (int i = n-p+1; i < n; ++i) {
    if (hi[i] > max) { max = hi[i]; up = n-i; }
    if (lo[i] < min) { min = lo[i]; dn = n-i; }
  }
  double aup = 100.0 * (p - up) / p;
  double adn = 100.0 * (p - dn) / p;
  return aup - adn;
}
