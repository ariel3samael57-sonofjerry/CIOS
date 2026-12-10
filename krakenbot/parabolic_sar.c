#include <stdbool.h>
double parabolic_sar(double high, double low, double prev_sar, double af, bool is_long) {
  double sar = prev_sar + af * ((is_long ? high : low) - prev_sar);
  if (is_long && low < sar) { is_long = false; sar = high; af = 0.02; }
  else if (!is_long && high > sar) { is_long = true; sar = low; af = 0.02; }
  if (af < 0.2) af += 0.02;
  return sar;
}
