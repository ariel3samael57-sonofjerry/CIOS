#include <stddef.h>

static double mean(const double *s, size_t n) {
  double m = 0.0;
  for (size_t i = 0; i < n; i++) m += s[i];
  return m / n;
}

double hurst_estimator(const double *series, size_t n) {
  if (n < 2) return 0.5;
  double m = mean(series, n);
  double adj = 0.0, maxa = 0.0, mina = 0.0;
  for (size_t i = 0; i < n; i++) {
    adj += series[i] - m;
    if (adj > maxa) maxa = adj;
    if (adj < mina) mina = adj;
  }
  double R = maxa - mina;
  double var = 0.0;
  for (size_t i = 0; i < n; i++) {
    double d = series[i] - m;
    var += d * d;
  }
  double S = (var > 0.0) ? (var / n) : 1.0;
  return (R > 0.0 && S > 0.0) ? (R / S) : 0.5;
}
