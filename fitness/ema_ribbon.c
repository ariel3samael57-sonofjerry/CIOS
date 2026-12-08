#include "fitness.h"
double ema_ribbon_term(double closes[], int n, int tfs[]) {
  double w = 0.0;
  for (int i=0; i<3; i++) {
    double e = ema(closes, n, tfs[i]);
    w += (e > closes[n-1]) ? 0.1 : -0.05;
  }
  return w;
}
