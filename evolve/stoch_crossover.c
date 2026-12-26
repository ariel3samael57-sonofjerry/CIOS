#include <stdint.h>
int stoch_crossover_backtest(const double *closes, size_t n, double *equity) {
  if (!closes || !equity || n < 14) return 0;
  double k = 50.0;
  for (size_t i = 14; i < n; ++i) {
    double hh = closes[i], ll = closes[i];
    for (size_t j = i-13; j <= i; ++j) { if (closes[j]>hh) hh=closes[j]; if (closes[j]<ll) ll=closes[j]; }
    double kk = (hh > ll) ? 100.0 * (closes[i] - ll) / (hh - ll) : 50.0;
    if (kk > 80.0 && k <= 80.0) *equity *= 0.99; else if (kk < 20.0 && k >= 20.0) *equity *= 1.01;
    k = kk;
  }
  return 1;
}
