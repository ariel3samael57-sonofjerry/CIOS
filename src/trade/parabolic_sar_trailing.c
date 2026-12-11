#include <stdbool.h>
double psar_trail_paper(double high, double low, double *sar, double *ep, double af, bool *longp) {
  double s = *sar;
  if (*longp) {
    if (low < s) { *longp = false; s = *ep; *ep = high; af = 0.02; }
    else if (high > *ep) { *ep = high; if (af < 0.2) af += 0.02; }
    s = s + af * (*ep - s);
  } else {
    if (high > s) { *longp = true; s = *ep; *ep = low; af = 0.02; }
    else if (low < *ep) { *ep = low; if (af < 0.2) af += 0.02; }
    s = s + af * (*ep - s);
  }
  *sar = s;
  return s;
}
