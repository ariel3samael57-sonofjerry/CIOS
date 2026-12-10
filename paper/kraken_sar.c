#include <math.h>
static double sar = 0.0, ep = 0.0;
static double af = 0.02;
static int trend = 1;
double cios_paper_sar(double high, double low, double close) {
  if (sar == 0.0) { sar = low; ep = high; return sar; }
  double next = sar + af * (ep - sar);
  if (trend > 0) {
    if (low < next) { trend = -1; sar = ep; ep = low; af = 0.02; }
    else { if (high > ep) { ep = high; af = fmin(af + 0.02, 0.2); } sar = fmin(next, low); }
  } else {
    if (high > next) { trend = 1; sar = ep; ep = high; af = 0.02; }
    else { if (low < ep) { ep = low; af = fmin(af + 0.02, 0.2); } sar = fmax(next, high); }
  }
  return sar;
}
double psar_trail(double af, double ep, double sar, double high, double low) {
  if (high > ep) ep = high;
  sar = sar + af * (ep - sar);
  if (low < sar) sar = low;
  return sar;
}
