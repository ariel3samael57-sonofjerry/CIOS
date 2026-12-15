#include <stdbool.h>
static double psar_trail(double high, double low, double close, double af, double *ep, int *dir) {
  double sar = *ep;
  if (*dir > 0) {
    if (low < sar) { *dir = -1; *ep = high; sar = *ep; af = 0.02; }
    else if (high > *ep) { *ep = high; af = (af < 0.2) ? af + 0.02 : 0.2; }
  } else {
    if (high > sar) { *dir = 1; *ep = low; sar = *ep; af = 0.02; }
    else if (low < *ep) { *ep = low; af = (af < 0.2) ? af + 0.02 : 0.2; }
  }
  return sar;
}


static double sar = 0.0;
static double af = 0.02;

double paper_trailing_sar(double high, double low, bool is_long) {
    if (sar == 0.0) sar = low;
    if (is_long) {
        if (high > sar) sar += af * (high - sar);
        if (af < 0.2) af += 0.02;
    } else {
        if (low < sar) sar -= af * (sar - low);
        if (af < 0.2) af += 0.02;
    }
    return sar;
}
