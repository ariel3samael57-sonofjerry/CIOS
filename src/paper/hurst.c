#include <math.h>
static double rs_hurst(const double *x, int n) {
  double m = 0.0; for (int i = 0; i < n; i++) m += x[i]; m /= n;
  double y = 0.0, r = 0.0, s = 0.0, max = 0.0, min = 0.0;
  for (int i = 0; i < n; i++) {
    y += x[i] - m; if (y > max) max = y; if (y < min) min = y;
    r = max - min; s += (x[i] - m) * (x[i] - m);
  }
  s = sqrt(s / n); return (s > 0.0) ? log(r / s) / log(n) : 0.5;
}
