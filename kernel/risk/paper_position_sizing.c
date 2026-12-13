#include <math.h>
double vol_scaled_kelly(double p, double b, double vol) {
  if (vol <= 0.0) return 0.0;
  double k = p - (1.0 - p) / b;
  if (k < 0.0) return 0.0;
  return k / vol;
}
