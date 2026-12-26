#include <stdbool.h>
static double sar_trail(double high, double low, double sar, double af, double max_af, bool is_long) {
  double next = sar + af * ((is_long ? high : low) - sar);
  if ((is_long && next > low) || (!is_long && next < high)) next = is_long ? low : high;
  if (af < max_af) af += 0.02;
  if (af > max_af) af = max_af;
  return next;
}
