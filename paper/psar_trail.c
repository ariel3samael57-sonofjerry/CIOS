#include <math.h>
static double psar_trail(double high, double low, double sar, double af, int is_long) {
  double next = sar + af * (is_long ? (high - sar) : (sar - low));
  if (is_long && next > low) next = low;
  if (!is_long && next < high) next = high;
  return next;
}
