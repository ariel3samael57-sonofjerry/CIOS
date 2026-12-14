#include "cios.h"
int rsi_div_scan(const double *p, int n, double *out) {
  if (n < 14) return 0;
  double avg_g = 0, avg_l = 0;
  for (int i = 1; i < 14; i++) {
    double d = p[i] - p[i-1];
    if (d > 0) avg_g += d; else avg_l -= d;
  }
  double rsi = 100 - 100 / (1 + avg_g / avg_l);
  *out = rsi;
  return 1;
}
