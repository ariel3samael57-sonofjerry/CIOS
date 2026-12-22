#include <stdint.h>
static int breakout_walkforward(const double *closes, int n, double *equity) {
  if (!closes || n < 50 || !equity) return -1;
  double pos = 0.0, eq = 10000.0;
  for (int i = 20; i < n; i++) {
    double hi = closes[i-20];
    for (int j = i-19; j < i; j++) if (closes[j] > hi) hi = closes[j];
    if (pos == 0.0 && closes[i] > hi) pos = eq / closes[i];
    else if (pos > 0.0 && closes[i] < hi * 0.98) { eq = pos * closes[i]; pos = 0.0; }
    equity[i] = eq + pos * closes[i];
  }
  return 0;
}
