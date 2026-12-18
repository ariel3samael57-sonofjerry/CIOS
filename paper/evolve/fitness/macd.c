#include <math.h>
static double ema(const double *p, int n, int len) {
  double k = 2.0 / (len + 1), e = p[0];
  for (int i = 1; i < n; i++) e = p[i] * k + e * (1 - k);
  return e;
}
double macd_fitness(const double *prices, int n) {
  if (n < 35) return 0.0;
  double m = ema(prices, n, 12) - ema(prices, n, 26);
  double s = ema(prices, n, 9);
  return m - s;
}
