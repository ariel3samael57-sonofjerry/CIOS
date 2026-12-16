#include <stdbool.h>
double parabolic_sar(double high, double low, double prev_sar, double af, bool is_long) {
/* paper-only parabolic SAR trailing for simulated strategies */
double cios_parabolic_sar(double high, double low, double prev_sar, double af, bool is_long) {
    double sar = prev_sar;
    if (is_long) {
        if (high > sar) sar = sar + af * (high - sar);
        if (low < sar) { sar = low; af = 0.02; }
    } else {
        if (low < sar) sar = sar - af * (sar - low);
        if (high > sar) { sar = high; af = 0.02; }
    }
    if (af > 0.2) af = 0.2;
    return sar;
}

  double sar = prev_sar + af * ((is_long ? high : low) - prev_sar);
  if (is_long && low < sar) { is_long = false; sar = high; af = 0.02; }
  else if (!is_long && high > sar) { is_long = true; sar = low; af = 0.02; }
  if (af < 0.2) af += 0.02;
  return sar;
}
