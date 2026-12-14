#include <math.h>
double psar_next(double high, double low, double *sar, double *af, double *ep, int *dir, double af_inc, double af_max) {
  double next = *sar + *af * (*ep - *sar);
  if (*dir > 0) {
    if (low < next) { *dir = -1; next = *ep; *af = af_inc; *ep = low; }
    else if (high > *ep) { *ep = high; if (*af < af_max) *af += af_inc; }
  } else {
    if (high > next) { *dir = 1; next = *ep; *af = af_inc; *ep = high; }
    else if (low < *ep) { *ep = low; if (*af < af_max) *af += af_inc; }
  }
  *sar = next;
  return next;
}
#include <stddef.h>

double psar_next(double high, double low, double prev_sar, double af, int is_long) {
    double sar = prev_sar + af * (is_long ? (high - prev_sar) : (low - prev_sar));
    if ((is_long && sar > low) || (!is_long && sar < high)) sar = is_long ? low : high;
    return sar;
}
