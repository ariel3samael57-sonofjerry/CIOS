#include "report.h"

static double downside(double *r, int n, double mar) {
  double sum = 0.0; int c = 0;
  for (int i = 0; i < n; i++) if (r[i] < mar) { double d = r[i]-mar; sum += d*d; c++; }
  return c ? sum / c : 0.0;
}

double sortino_rolling(double *returns, int n, int win, double mar) {
  if (n < win || win < 2) return 0.0;
  double sum = 0.0, dd = 0.0;
  for (int i = n-win; i < n; i++) sum += returns[i];
  double mu = sum / win;
  dd = downside(returns + n - win, win, mar);
  return dd > 0.0 ? (mu - mar) / sqrt(dd) : 0.0;
}
